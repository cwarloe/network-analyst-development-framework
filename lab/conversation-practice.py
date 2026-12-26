#!/usr/bin/env python3
"""Instructor-only fixture for Lesson 02: real benign HTTP over IPv4 loopback."""
import argparse
from http.server import BaseHTTPRequestHandler, HTTPServer
import subprocess

HOST = "127.0.0.1"
CASES = {
    "a": (
        ("inventory.training.test", "/health", 200, "Service ready.\n"),
        ("inventory.training.test", "/stock/current", 503, "Stock list temporarily unavailable.\n"),
    ),
    "b": (
        ("dispatch.training.test", "/health", 200, "Service ready.\n"),
        ("dispatch.training.test", "/dispatch/jobs/42", 200, '{"job":42,"state":"awaiting_pickup"}\n'),
        ("dispatch.training.test", "/health", 200, "Service ready.\n"),
    ),
}


def handler(case):
    routes = {(host, path): (code, body) for host, path, code, body in CASES[case]}

    class Handler(BaseHTTPRequestHandler):
        def do_GET(self):
            code, body = routes.get((self.headers.get("Host"), self.path),
                                    (404, "Unknown training request.\n"))
            data = body.encode()
            self.send_response(code)
            self.send_header("Content-Type", "application/json" if body.startswith("{") else "text/plain")
            self.send_header("Content-Length", str(len(data)))
            self.send_header("Connection", "close")
            self.end_headers()
            self.wfile.write(data)

        def log_message(self, *_):
            pass

    return Handler


def emit(case, port):
    for host, path, expected, body in CASES[case]:
        p = subprocess.run(["curl", "-q", "--noproxy", "*", "--max-time", "3", "--http1.1",
                            "-sS", "-H", f"Host: {host}", "-w", "\n%{http_code}",
                            f"http://{HOST}:{port}{path}"], capture_output=True,
                           text=True, timeout=5, check=True)
        actual_body, status = p.stdout.rsplit("\n", 1)
        if (int(status), actual_body) != (expected, body):
            raise RuntimeError("Unexpected instructor fixture response")
    print("Conversation workload complete", flush=True)


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("action", choices=["serve", "emit"])
    ap.add_argument("--case", choices=CASES, required=True)
    ap.add_argument("--port", type=int, default=18089)
    args = ap.parse_args()
    if not 1024 <= args.port <= 65535:
        ap.error("Use an unprivileged TCP port")
    if args.action == "emit":
        emit(args.case, args.port)
    else:
        with HTTPServer((HOST, args.port), handler(args.case)) as server:
            print("Conversation fixture ready", flush=True)
            try:
                server.serve_forever()
            except KeyboardInterrupt:
                pass


if __name__ == "__main__":
    main()
