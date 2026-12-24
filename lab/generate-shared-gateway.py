#!/usr/bin/env python3
"""Generate an isolated live DNS/HTTP/TLS training capture, no external traffic.

Uses actual sockets and native curl; only tcpdump requires capture permission.
Real loopback packets are rewritten offline into documentation addresses and
standard ports. Relative timing, bytes, requests and TLS handshakes preserved.
"""
import argparse
from contextlib import ExitStack
from http.server import BaseHTTPRequestHandler, HTTPServer
import importlib.util
import os
from pathlib import Path
import shutil
import socket
import ssl
import subprocess
import sys
import tempfile
import threading
import time

HERE = Path(__file__).resolve().parent
HOST = "127.0.0.1"
GATEWAY = "198.51.100.40"
RESOLVER = "192.0.2.53"
NAMES = ("directory", "portal", "audit", "reports", "archive")
DNS, HTTP, TLS = 1153, 18080, 18453


def load(file):
    sys.dont_write_bytecode = True
    spec = importlib.util.spec_from_file_location(file, HERE / file)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class Handler(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"

    def do_GET(self):
        host = self.headers.get("Host")
        if (host, self.path) == ("directory.training.test", "/health"):
            status, body = 200, b"ready\n"
        elif (host, self.path) == ("reports.training.test", "/quarterly"):
            status, body = 403, b"access denied\n"
        elif host in ("portal.training.test", "archive.training.test"):
            status, body = 200, b"training response\n"
        else:
            status, body = 404, b"not found\n"
        self.send_response(status)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Connection", "close")
        self.end_headers()
        self.wfile.write(body)
        self.close_connection = True

    def log_message(self, *_args):
        pass


def run(args, **kw):
    env = dict(os.environ)
    env.pop("SSLKEYLOGFILE", None)
    return subprocess.run(args, check=True, capture_output=True, text=True,
                          timeout=15, env=env, **kw).stdout


def generate(output):
    dns = load("dns-http-lab.py")
    tls = load("tls-visibility-lab.py")
    rewrite = load("generate-captures.py")
    try:
        with tempfile.TemporaryDirectory(prefix="nadf-gateway-") as d, ExitStack() as stack:
            temp = Path(d)
            # No system trust store modification; key and public cert stay temporary.
            cert, key = temp / "cert.pem", temp / "key.pem"
            # Scope trust to the two named HTTPS services.
            run(["openssl", "req", "-new", "-newkey", "rsa:2048", "-nodes",
                 "-x509", "-sha256", "-days", "2", "-subj", "/CN=portal.training.test",
                 "-addext", "subjectAltName=DNS:portal.training.test,DNS:archive.training.test",
                 "-keyout", str(key), "-out", str(cert)])
            ctx = tls.context(cert, key, ssl.TLSVersion.TLSv1_3)

            class TLSService(tls.LabServer):
                def __init__(self):
                    self.context = ctx
                    HTTPServer.__init__(self, (HOST, TLS), Handler)

            resolver = stack.enter_context(dns.DNSService((HOST, DNS), dns.DNSHandler))
            resolver.fixture = dns.load_dns()
            resolver.fixture.RECORDS = {name + ".training.test.": GATEWAY for name in NAMES}
            web = stack.enter_context(dns.HTTPService((HOST, HTTP), Handler))
            encrypted = stack.enter_context(TLSService())
            servers = (resolver, web, encrypted)
            workers = [threading.Thread(target=s.serve_forever, daemon=True) for s in servers]
            for worker in workers:
                worker.start()
            raw = temp / "raw.pcap"
            capture_log = temp / "tcpdump.log"
            prefix = [] if os.geteuid() == 0 else ["sudo", "-n"]
            user = run(["id", "-un"]).strip()
            with capture_log.open("wb") as log:
                cap = subprocess.Popen(prefix + ["timeout", "--signal=INT", "12s", "tcpdump",
                    "-i", "lo", "-n", "-U", "-s", "0", "-Z", user, "-w", str(raw),
                    f"host {HOST} and (udp port {DNS} or tcp port {HTTP} or tcp port {TLS})"],
                    stdout=log, stderr=subprocess.STDOUT)
                try:
                    deadline = time.monotonic() + 5
                    while "listening on" not in capture_log.read_text():
                        if cap.poll() is not None or time.monotonic() >= deadline:
                            raise RuntimeError(capture_log.read_text())
                        time.sleep(.05)
                    for short, scheme, path, status in (
                        ("directory", "http", "/health", 200),
                        ("portal", "https", "/home", 200),
                        ("audit", None, None, None),
                        ("reports", "http", "/quarterly", 403),
                        ("archive", "https", "/download", 200),
                    ):
                        name = short + ".training.test"
                        reply = run(["dig", "+time=1", "+tries=1", "+norecurse", "+noedns",
                                     "@" + HOST, "-p", str(DNS), name + ".", "A"])
                        if "status: NOERROR" not in reply or GATEWAY not in reply:
                            raise RuntimeError(reply)
                        if scheme:
                            standard, actual = (80, HTTP) if scheme == "http" else (443, TLS)
                            args = ["curl", "-q", "--noproxy", "*", "--max-time", "3",
                                    "--connect-to", f"{name}:{standard}:{HOST}:{actual}",
                                    "-sS", "-o", "-", "-w", "\n%{http_code}"]
                            if scheme == "https":
                                args += ["--cacert", str(cert)]
                            response = run(args + [f"{scheme}://{name}{path}"])
                            if response.splitlines()[-1] != str(status):
                                raise RuntimeError(response)
                        time.sleep(.15)
                    if cap.wait(timeout=14) not in (0, 124):
                        raise RuntimeError(capture_log.read_text())
                    # Preserve capture timestamps, real L4/application bytes and
                    # exchange ordering; map only packet headers/checksums.
                    rewrite.anonymize(str(raw), str(output), {DNS: 53, HTTP: 80, TLS: 443},
                                      {DNS: RESOLVER, HTTP: GATEWAY, TLS: GATEWAY})
                finally:
                    if cap.poll() is None:
                        cap.terminate()
                        cap.wait(timeout=14)
                    for server in servers:
                        server.shutdown()
                    for worker in workers:
                        worker.join(timeout=5)
    finally:
        # Imported legacy generator creates a temporary directory at import.
        shutil.rmtree(rewrite.TMP, ignore_errors=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    if args.output.exists():
        parser.error("choose a fresh output file (will not overwrite)")
    generate(args.output)
