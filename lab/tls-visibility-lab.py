#!/usr/bin/env python3
"""Controlled two-port HTTPS fixture, on IPv4 loopback only.

A fresh, short-lived lab certificate is generated at startup with openssl.
Only the public cert is written to the specified learner-accessible path.
The private key stays in a temporary instructor directory and is not retained.
No OS trust store, hosts file, firewall, privileged port or external request.
"""
import argparse
from contextlib import ExitStack
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
import shutil
import signal
import socket
import ssl
import subprocess
import tempfile
import threading
import time
import sys

HOST = "127.0.0.1"
NAME = "files.training.test"
PORT12 = 18442
PORT13 = 18443


class LabHandler(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"

    def do_GET(self):
        expected_host = NAME + ":" + str(self.server.server_port)
        status = 200 if self.path == "/health" and self.headers.get("Host") == expected_host else 404
        body = b'{"service":"files","state":"ready"}\n' if status == 200 else b'{"state":"not-found"}\n'
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Connection", "close")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)
        self.close_connection = True

    def log_message(self, fmt, *args):
        print("HTTP", self.connection.version(), fmt % args, flush=True)


class LabServer(HTTPServer):
    allow_reuse_address = False

    def __init__(self, port, context):
        self.context = context
        super().__init__((HOST, port), LabHandler)

    def server_bind(self):
        if hasattr(socket, "SO_EXCLUSIVEADDRUSE"):
            self.socket.setsockopt(socket.SOL_SOCKET, socket.SO_EXCLUSIVEADDRUSE, 1)
        super().server_bind()

    def get_request(self):
        raw, peer = self.socket.accept()
        raw.settimeout(4)
        try:
            return self.context.wrap_socket(raw, server_side=True), peer
        except (OSError, ssl.SSLError):
            raw.close()
            raise


def generate_certificate(path):
    cert, key = path / "cert.pem", path / "key.pem"
    result = subprocess.run([
        "openssl", "req", "-new", "-newkey", "rsa:2048", "-nodes",
        "-x509", "-sha256", "-days", "2", "-subj", "/CN=" + NAME,
        "-addext", "subjectAltName=DNS:" + NAME,
        "-addext", "basicConstraints=critical,CA:FALSE",
        "-addext", "extendedKeyUsage=serverAuth",
        "-keyout", str(key), "-out", str(cert),
    ], capture_output=True, text=True, timeout=20)
    if result.returncode:
        raise ValueError("openssl certificate generation failed: " + result.stderr[-500:])
    return cert, key


def context(cert, key, version):
    ctx = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
    ctx.minimum_version = ctx.maximum_version = version
    ctx.load_cert_chain(cert, key)
    return ctx


def serve(cert_out, port12, port13):
    if not ssl.HAS_TLSv1_3:
        raise ValueError("Python/OpenSSL does not support TLS 1.3")
    if cert_out.exists() or cert_out.is_symlink():
        raise ValueError("Choose a fresh certificate output filename; no overwrite")
    with tempfile.TemporaryDirectory(prefix="nadf-tls-private-") as temp, ExitStack() as stack:
        cert, key = generate_certificate(Path(temp))
        tasks = [
            stack.enter_context(LabServer(port12, context(cert, key, ssl.TLSVersion.TLSv1_2))),
            stack.enter_context(LabServer(port13, context(cert, key, ssl.TLSVersion.TLSv1_3))),
        ]
        # Bind both ports before publishing cert; exclusive create prevents overwrite.
        with cert.open("rb") as source, cert_out.open("xb") as output:
            shutil.copyfileobj(source, output)
        workers = [threading.Thread(target=s.serve_forever, daemon=True) for s in tasks]
        for worker in workers:
            worker.start()
        print(f"TLS fixture ready: TLS 1.2={HOST}:{port12}; TLS 1.3={HOST}:{port13}; "
              f"public cert={cert_out}", flush=True)
        try:
            while all(worker.is_alive() for worker in workers):
                time.sleep(.25)
            raise RuntimeError("TLS server stopped unexpectedly")
        finally:
            for server in tasks:
                server.shutdown()
            for worker in workers:
                worker.join(timeout=5)


def verify(cert, port12, port13):
    if not cert.is_file():
        raise ValueError("Public certificate not found")
    for port, expected in ((port12, "TLSv1.2"), (port13, "TLSv1.3")):
        ctx = ssl.create_default_context(cafile=str(cert))
        with socket.create_connection((HOST, port), timeout=4) as raw:
            with ctx.wrap_socket(raw, server_hostname=NAME) as channel:
                if channel.version() != expected:
                    raise ValueError("Unexpected negotiated TLS version")
                channel.sendall(f"GET /health HTTP/1.1\r\nHost: {NAME}:{port}\r\nConnection: close\r\n\r\n".encode())
                data = b""
                while True:
                    chunk = channel.recv(4096)
                    if not chunk:
                        break
                    data += chunk
                if not data.startswith(b"HTTP/1.1 200 ") or b'"state":"ready"' not in data:
                    raise ValueError("Unexpected HTTPS response")
        print(f"Ready: {expected}; certificate verified; HTTPS 200")
    print("Fixture readiness only; check learner's native tool and capture permissions separately.")


def interrupt(_signum, _frame):
    raise KeyboardInterrupt


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("action", choices=("serve", "verify"))
    p.add_argument("--cert", type=Path, required=True, help="Public certificate path; fresh on serve")
    p.add_argument("--tls12-port", type=int, default=PORT12)
    p.add_argument("--tls13-port", type=int, default=PORT13)
    a = p.parse_args()
    if a.tls12_port == a.tls13_port or not all(1024 <= v <= 65535 for v in (a.tls12_port, a.tls13_port)):
        p.error("Choose two distinct unprivileged ports")
    try:
        if a.action == "serve":
            # Let normal POSIX service termination unwind the temporary key.
            signal.signal(signal.SIGTERM, interrupt)
            serve(a.cert, a.tls12_port, a.tls13_port)
        else:
            verify(a.cert, a.tls12_port, a.tls13_port)
    except KeyboardInterrupt:
        return 0
    except (OSError, ValueError, RuntimeError, subprocess.SubprocessError) as exc:
        print("TLS lab stopped:", exc, file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
