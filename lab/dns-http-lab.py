#!/usr/bin/env python3
"""D3.1: controlled real UDP DNS + HTTP exercises on IPv4 loopback.

Stage this script and dns-failure-lab.py in the same directory. No root,
network settings, external lookups, system service installation or persistence.
"""
import argparse
from datetime import datetime, timezone
import http.client
from http.server import BaseHTTPRequestHandler, HTTPServer
import importlib.util
from pathlib import Path
import socket
import socketserver
import struct
import sys
import threading

HOST = "127.0.0.1"
DNS_PORT = 1053
HTTP_PORT = 18080
# DNS and HTTP are intentionally configured independently.
DNS_NAMES = ("orders.training.test.", "catalog.training.test.")
HTTP_CASES = {"orders.training.test": 503,
              "catalog.training.test": 200,
              "reports.training.test": 200}


def log(message):
    print(datetime.now(timezone.utc).isoformat(), message, flush=True)


def load_dns():
    sys.dont_write_bytecode = True
    spec = importlib.util.spec_from_file_location(
        "nadf_dns_fixture", Path(__file__).with_name("dns-failure-lab.py"))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    # Only change the imported module's in-process training state; original script unchanged.
    module.RECORDS = {name: HOST for name in DNS_NAMES}
    module.FAIL = set()
    module.SILENT = set()
    return module


class ExclusiveBind:
    allow_reuse_address = False

    def server_bind(self):
        if hasattr(socket, "SO_EXCLUSIVEADDRUSE"):
            self.socket.setsockopt(socket.SOL_SOCKET, socket.SO_EXCLUSIVEADDRUSE, 1)
        super().server_bind()


class DNSHandler(socketserver.BaseRequestHandler):
    def handle(self):
        packet, sock = self.request
        try:
            response, name, kind, outcome = self.server.fixture.reply(packet)
        except (ValueError, UnicodeError, struct.error):
            return
        if response is not None:
            sock.sendto(response, self.client_address)
        log(f"DNS {self.client_address[0]}:{self.client_address[1]} {name} type={kind} {outcome}")


class DNSService(ExclusiveBind, socketserver.UDPServer):
    pass


class HTTPHandler(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.0"

    def setup(self):
        super().setup()
        self.connection.settimeout(3)

    def do_GET(self):
        host = self.headers.get("Host", "").split(":")[0].lower().rstrip(".")
        status = HTTP_CASES.get(host, 404) if self.path == "/health" else 404
        message = {200: b"Service ready.\n",
                   503: b"Service temporarily unavailable.\n",
                   404: b"Unknown lab request.\n"}[status]
        self.send_response(status)
        self.send_header("Content-Type", "text/plain; charset=utf-8")
        self.send_header("Content-Length", str(len(message)))
        self.end_headers()
        self.wfile.write(message)
        log(f"HTTP {self.client_address[0]}:{self.client_address[1]} host={host!r} path={self.path!r} status={status}")

    def log_message(self, fmt, *args):
        pass  # log only the bounded observations above


class HTTPService(ExclusiveBind, HTTPServer):
    pass


def serve(dns_port, http_port):
    # Bind both before reporting readiness; if the second bind fails the first closes.
    with DNSService((HOST, dns_port), DNSHandler) as resolver:
        resolver.fixture = load_dns()
        with HTTPService((HOST, http_port), HTTPHandler) as web:
            worker = threading.Thread(target=web.serve_forever, daemon=True)
            worker.start()
            log(f"D3.1 listening on UDP {HOST}:{dns_port} and HTTP {HOST}:{http_port}.")
            try:
                resolver.serve_forever()
            finally:
                web.shutdown()
                worker.join()


def verify(dns_port, http_port):
    dns = load_dns()
    for name, expected_dns, expected_http in [
        ("orders.training.test", (0, 1, 0), 503),
        ("catalog.training.test", (0, 1, 0), 200),
        ("reports.training.test", (3, 0, 1), 200),
    ]:
        result = dns.query(dns_port, name + ".", dns.A)
        if result is None or result[:3] != expected_dns:
            raise ValueError(f"Unexpected DNS result for {name}")
        if expected_dns[1]:
            expected_record = dns.rr(b"\xc0\x0c", dns.A, 60, socket.inet_aton(HOST))
            if result[3] != expected_record:
                raise ValueError(f"Unexpected address for {name}")
        if expected_dns[2] and result[3] != dns.authority_soa():
            raise ValueError(f"Unexpected negative authority for {name}")
        # Deliberately bypass DNS by connecting to the known lab address, using the requested Host.
        conn = http.client.HTTPConnection(HOST, http_port, timeout=3)
        try:
            conn.request("GET", "/health", headers={"Host": f"{name}:{http_port}"})
            response = conn.getresponse()
            response.read()
            if response.status != expected_http:
                raise ValueError(f"Unexpected HTTP result for {name}: {response.status}")
        finally:
            conn.close()
        print(f"Ready: {name} DNS {result[:3]}, direct HTTP {expected_http}")
    print("Both endpoints verified; check the native learner tools and access separately.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("serve", "verify"))
    parser.add_argument("--dns-port", type=int, default=DNS_PORT)
    parser.add_argument("--http-port", type=int, default=HTTP_PORT)
    args = parser.parse_args()
    if not all(1024 <= p <= 65535 for p in (args.dns_port, args.http_port)):
        parser.error("use unprivileged ports (1024–65535)")
    try:
        if args.action == "serve":
            serve(args.dns_port, args.http_port)
        else:
            verify(args.dns_port, args.http_port)
    except KeyboardInterrupt:
        return 0
    except (OSError, ValueError, http.client.HTTPException) as exc:
        print(f"D3.1 stopped: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
