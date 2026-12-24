#!/usr/bin/env python3
"""Instructor-owned local HTTP fixture for response-timing investigation."""
import argparse
from http.server import BaseHTTPRequestHandler, HTTPServer
import subprocess
import sys
import time

HOST = "127.0.0.1"
PORT = 18081
FIRST, LAST = b"part-one\n", b"part-two\n"
# Delay before headers, delay between body pieces. No traffic impairment.
CASES = {"/status": (0, 0), "/inventory": (1.3, 0),
         "/receipt": (0, 1.3), "/archive": (1.3, 1.3)}


class Handler(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"

    def do_GET(self):
        self.close_connection = True
        delays = CASES.get(self.path)
        if delays is None:
            self.send_error(404)
            return
        before, between = delays
        try:
            time.sleep(before)
            self.send_response(200)
            self.send_header("Content-Type", "text/plain")
            self.send_header("Content-Length", str(len(FIRST) + len(LAST)))
            self.send_header("Connection", "close")
            self.end_headers()
            self.wfile.write(FIRST)
            self.wfile.flush()
            time.sleep(between)
            self.wfile.write(LAST)
            self.wfile.flush()
        except (BrokenPipeError, ConnectionResetError, TimeoutError):
            pass

    def setup(self):
        super().setup()
        self.connection.settimeout(4)


class Server(HTTPServer):
    allow_reuse_address = False


def verify(port):
    # Readiness checks; do not share this output as a learner work product.
    for path, (before, between) in CASES.items():
        p = subprocess.run(
            ["curl", "--disable", "--noproxy", "*", "--http1.1", "--max-time", "8", "-sS",
             "-w", "\n%{http_code} %{time_connect} %{time_starttransfer} %{time_total}",
             f"http://{HOST}:{port}{path}"], capture_output=True, text=True, timeout=10)
        payload, metrics = p.stdout.rsplit("\n", 1)
        status, connect, start, total = metrics.split()
        connect, start, total = map(float, (connect, start, total))
        if (p.returncode or status != "200" or payload.encode() != FIRST + LAST
                or connect >= .7 or not (before - .2 <= start-connect < before + .7)
                or not (between - .2 <= total-start < between + .7)):
            raise ValueError("Unexpected readiness result for " + path)
    print("Four controlled HTTP timing cases ready; native curl checks passed.")


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("action", choices=("serve", "verify"))
    p.add_argument("--port", type=int, default=PORT)
    a = p.parse_args()
    if not 1024 <= a.port <= 65535:
        p.error("Use an assigned unprivileged port")
    try:
        if a.action == "verify":
            verify(a.port)
        else:
            with Server((HOST, a.port), Handler) as server:
                print(f"HTTP timing fixture ready on {HOST}:{a.port}", flush=True)
                server.serve_forever()
    except KeyboardInterrupt:
        pass
    except (OSError, ValueError, subprocess.TimeoutExpired) as exc:
        print(f"Timing fixture stopped: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
