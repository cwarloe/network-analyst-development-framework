#!/usr/bin/env python3
"""Private instructor fixture: real benign HTTP traffic, IPv4 loopback only."""
import argparse
from http.server import BaseHTTPRequestHandler, HTTPServer
import subprocess
import time

HOST = "127.0.0.1"
# Names are training labels, not public endpoints. All requests use loopback.
CASES = {
    "a": ("pulse.diag.training.test", "heartbeat.ops.training.test", "docs.warehouse.training.test", 202),
    "b": ("sync.facility.training.test", "heartbeat.maintenance.training.test", "sync.facility.training.test", 403),
}
SAMPLE = "TRAINING SAMPLE ONLY. " * 64


def handler(case):
    primary, control, report, status = CASES[case]
    class Handler(BaseHTTPRequestHandler):
        def reply(self, code):
            body = f"Training response {code}\n".encode()
            self.send_response(code)
            self.send_header("Content-Type", "text/plain")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        def do_GET(self):
            name = self.headers.get("Host", "").split(":")[0]
            code = 200 if (name, self.path) in ((primary, "/check"), (control, "/health")) else 404
            self.reply(code)

        def do_POST(self):
            name = self.headers.get("Host", "").split(":")[0]
            length = int(self.headers.get("Content-Length", "0"))
            if not 0 <= length <= 4096:
                self.reply(413)
                return
            body = self.rfile.read(length)
            self.reply(status if (name, self.path, body) == (report, "/report", SAMPLE.encode()) else 400)

        def log_message(self, *_):
            pass
    return Handler


def request(port, name, path, payload=None):
    args = ["curl", "-q", "--noproxy", "*", "--max-time", "3", "--http1.1",
            "--silent", "--show-error", "--output", "-", "--write-out", "\\n%{http_code}",
            "-H", f"Host: {name}"]
    if payload is not None:
        args += ["--data-binary", payload]
    args.append(f"http://{HOST}:{port}{path}")
    result = subprocess.run(args, capture_output=True, text=True, timeout=5, check=True)
    return int(result.stdout.splitlines()[-1])


def emit(case, port):
    primary, control, report, expected = CASES[case]
    codes = []
    for _ in range(3):
        codes.extend((request(port, primary, "/check"), request(port, control, "/health")))
        time.sleep(.4)
    codes.append(request(port, report, "/report", SAMPLE))
    if codes != [200] * 6 + [expected]:
        raise RuntimeError("Unexpected responses; check instructor readiness")
    print("Training workload complete", flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=["serve", "emit"])
    parser.add_argument("--case", choices=["a", "b"], required=True)
    parser.add_argument("--port", type=int, default=18088)
    args = parser.parse_args()
    if not 1024 <= args.port <= 65535:
        parser.error("Use an unprivileged TCP port")
    if args.action == "emit":
        emit(args.case, args.port)
    else:
        with HTTPServer((HOST, args.port), handler(args.case)) as server:
            print("Explanation fixture ready", flush=True)
            try:
                server.serve_forever()
            except KeyboardInterrupt:
                pass


if __name__ == "__main__":
    main()
