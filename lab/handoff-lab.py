#!/usr/bin/env python3
"""Instructor-only, loopback-only before/after HTTP cases; no OS changes."""
import argparse
from contextlib import ExitStack
from http.server import BaseHTTPRequestHandler, HTTPServer
import socket
import threading

HOST = "127.0.0.1"
# None deliberately reserves a TCP port without listening. It is a refusal case,
# not a routed outage or a simulated firewall. Codes are real HTTP responses.
CASES = {
    ("a", "before"): (None, 403),
    ("a", "after"): (200, 403),
    ("b", "before"): (503, 403),
    ("b", "after"): (503, 200),
}


def handler(status, control=False):
    class Handler(BaseHTTPRequestHandler):
        def do_GET(self):
            code = 200 if control and self.path == "/control" else (
                status if self.path == "/work" else 404)
            body = f"Training endpoint response: {code}\n".encode()
            self.send_response(code)
            self.send_header("Content-Type", "text/plain")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        def log_message(self, *_):
            pass
    return Handler


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=["serve"])
    parser.add_argument("--case", choices=["a", "b"], required=True)
    parser.add_argument("--phase", choices=["before", "after"], required=True)
    parser.add_argument("--primary-port", type=int, default=18086)
    parser.add_argument("--secondary-port", type=int, default=18087)
    args = parser.parse_args()
    ports = (args.primary_port, args.secondary_port)
    if len(set(ports)) != 2 or any(not 1024 <= p <= 65535 for p in ports):
        parser.error("Use distinct unprivileged TCP ports")
    with ExitStack() as stack:
        servers = []
        for i, (port, status) in enumerate(zip(ports, CASES[args.case, args.phase])):
            if status is None:
                reserved = stack.enter_context(socket.socket())
                reserved.bind((HOST, port))
            else:
                server = stack.enter_context(HTTPServer((HOST, port), handler(status, i == 1)))
                servers.append(server)
        for server in servers:
            thread = threading.Thread(target=server.serve_forever, daemon=True)
            thread.start()
        print("Handoff fixture ready", flush=True)
        try:
            threading.Event().wait()
        except KeyboardInterrupt:
            pass
        finally:
            for server in servers:
                server.shutdown()


if __name__ == "__main__":
    main()
