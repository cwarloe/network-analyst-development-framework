#!/usr/bin/env python3
"""Instructor fixture: real DNS, TCP and HTTPS on IPv4 loopback only.

Stage this alongside dns-failure-lab.py, dns-http-lab.py, tls-visibility-lab.py.
The learner receives only the service inventory and fresh public certificate.
"""
import argparse
from contextlib import ExitStack
from http.server import BaseHTTPRequestHandler, HTTPServer
import importlib.util
import os
from pathlib import Path
import shutil
import signal
import socket
import ssl
import subprocess
import sys
import tempfile
import threading
import time

HOST = "127.0.0.1"
ZONE = ".training.test"
NAMES = ("dispatch", "inventory", "schedule", "billing", "metrics")


def load(filename):
    sys.dont_write_bytecode = True
    spec = importlib.util.spec_from_file_location(filename, Path(__file__).with_name(filename))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


dns_http = load("dns-http-lab.py")
tls = load("tls-visibility-lab.py")


class Handler(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"

    def do_GET(self):
        states = {n + ZONE: 200 for n in ("dispatch", "inventory", "billing")}
        states["metrics" + ZONE] = 503
        hostname = self.headers.get("Host", "").split(":")[0].lower()
        status = states.get(hostname, 404) if self.path == "/health" else 404
        body = {200: b'{"state":"ready"}\n', 503: b'{"state":"unavailable"}\n',
                404: b'{"state":"not-found"}\n'}[status]
        self.send_response(status)
        self.send_header("Connection", "close")
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)
        self.close_connection = True

    def log_message(self, fmt, *args):
        dns_http.log("HTTPS " + fmt % args)


class HTTPSService(tls.LabServer):
    def __init__(self, port, context):
        self.context = context
        HTTPServer.__init__(self, (HOST, port), Handler)


def certificate(path):
    cert, key = path / "cert.pem", path / "key.pem"
    san = ",".join("DNS:" + n + ZONE for n in NAMES if n != "billing")
    subprocess.run(["openssl", "req", "-new", "-newkey", "rsa:2048", "-nodes",
                    "-x509", "-sha256", "-days", "2", "-subj", "/CN=dispatch" + ZONE,
                    "-addext", "subjectAltName=" + san,
                    "-addext", "basicConstraints=critical,CA:FALSE",
                    "-addext", "extendedKeyUsage=serverAuth",
                    "-keyout", str(key), "-out", str(cert)],
                   check=True, capture_output=True, timeout=20)
    return cert, key


def serve(cert_out, dns_port, tls_port, closed_port):
    if cert_out.exists() or cert_out.is_symlink():
        raise ValueError("Choose a fresh public certificate filename; no overwrite")
    with tempfile.TemporaryDirectory(prefix="nadf-layered-private-") as tmp, ExitStack() as stack:
        cert, key = certificate(Path(tmp))
        ctx = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
        ctx.minimum_version = ssl.TLSVersion.TLSv1_2
        ctx.load_cert_chain(cert, key)
        resolver = stack.enter_context(dns_http.DNSService((HOST, dns_port), dns_http.DNSHandler))
        resolver.fixture = dns_http.load_dns()
        resolver.fixture.RECORDS = {n + ZONE + ".": HOST for n in NAMES if n != "inventory"}
        web = stack.enter_context(HTTPSService(tls_port, ctx))
        # Reserve the missing service's port without listening. No accidental listener.
        closed = stack.enter_context(socket.socket(socket.AF_INET, socket.SOCK_STREAM))
        if hasattr(socket, "SO_EXCLUSIVEADDRUSE"):
            closed.setsockopt(socket.SOL_SOCKET, socket.SO_EXCLUSIVEADDRUSE, 1)
        closed.bind((HOST, closed_port))
        with cert.open("rb") as source, cert_out.open("xb") as dest:
            shutil.copyfileobj(source, dest)
        servers = (resolver, web)
        workers = [threading.Thread(target=s.serve_forever, daemon=True) for s in servers]
        for w in workers:
            w.start()
        print(f"Layered fixture ready: {HOST}; DNS {dns_port}; HTTPS ports {tls_port}/{closed_port}; "
              f"public cert={cert_out}", flush=True)
        try:
            while all(w.is_alive() for w in workers):
                time.sleep(.2)
            raise RuntimeError("A lab server stopped unexpectedly")
        finally:
            for s in servers:
                s.shutdown()
            for w in workers:
                w.join(timeout=5)


def curl_request(cert, name, port):
    env = dict(os.environ)
    env.pop("SSLKEYLOGFILE", None)
    return subprocess.run(["curl", "-q", "--noproxy", "*", "--max-time", "4",
                           "--cacert", str(cert), "--resolve", f"{name}:{port}:{HOST}",
                           "-sS", "-o", "-", "-w", "\n%{http_code}",
                           f"https://{name}:{port}/health"],
                          capture_output=True, text=True, timeout=6, env=env)


def verify(cert, dns_port, tls_port, closed_port):
    dns = dns_http.load_dns()
    for short, expected_dns, expected_curl, expected_http in (
        ("dispatch", (0, 1, 0), 0, "200"),
        ("inventory", (3, 0, 1), 0, "200"),
        ("schedule", (0, 1, 0), 7, "000"),
        ("billing", (0, 1, 0), 60, "000"),
        ("metrics", (0, 1, 0), 0, "503"),
    ):
        name = short + ZONE
        result = dns.query(dns_port, name + ".", dns.A)
        if result is None or result[:3] != expected_dns:
            raise ValueError(f"{name}: unexpected DNS reply")
        if result[1] and result[3] != dns.rr(b"\xc0\x0c", dns.A, 60, socket.inet_aton(HOST)):
            raise ValueError(f"{name}: unexpected address")
        if result[2] and result[3] != dns.authority_soa():
            raise ValueError(f"{name}: unexpected negative authority")
        p = curl_request(cert, name, closed_port if short == "schedule" else tls_port)
        if p.returncode != expected_curl or p.stdout.splitlines()[-1:] != [expected_http]:
            raise ValueError(f"{name}: unexpected curl result {p.returncode}: {p.stderr}")
        print(f"{name}: DNS {result[:3]}, curl {p.returncode}, HTTP {expected_http}")
    print("Fixture readiness only; not learner assessment or GUI/ingestion evidence.")


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("action", choices=("serve", "verify"))
    p.add_argument("--cert", type=Path, required=True)
    p.add_argument("--dns-port", type=int, default=1153)
    p.add_argument("--tls-port", type=int, default=18453)
    p.add_argument("--closed-port", type=int, default=18454)
    a = p.parse_args()
    ports = (a.dns_port, a.tls_port, a.closed_port)
    if len(set(ports)) != 3 or not all(1024 <= port <= 65535 for port in ports):
        p.error("Choose three distinct unprivileged ports")
    try:
        if a.action == "serve":
            signal.signal(signal.SIGTERM, tls.interrupt)
            serve(a.cert, *ports)
        else:
            verify(a.cert, *ports)
    except KeyboardInterrupt:
        return 0
    except (OSError, ValueError, RuntimeError, subprocess.SubprocessError) as exc:
        print("Layered fixture stopped:", exc, file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
