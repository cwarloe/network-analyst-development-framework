#!/usr/bin/env python3
"""D3.2: bounded DNS timing exercise using real UDP exchanges on IPv4 loopback.

Requires the instructor's D2.3 service running, but not its source code.
Generates ordinary A lookups only, no external traffic or payload transfer.
Capture the emitted traffic with Wireshark. No learner CSV or output dataset.
"""
import argparse
import secrets
import socket
import struct
import sys
import time

NAMES = ("portal.training.test.", "archive.training.test.", "control.training.test.")
WINDOW_SECONDS = 8


def schedule(window):
    # Identical counts, unlike temporal distribution for one name.
    times = [(i + .1, NAMES[0]) for i in range(8)]
    times += [(i + .4, NAMES[1]) for i in range(8)]
    offsets = ([i + .7 for i in range(8)] if window == "reference"
               else [.55, .75, .95, 1.15, 5.55, 5.75, 5.95, 6.15])
    times += [(t, NAMES[2]) for t in offsets]
    return sorted(times)


def positive(port, name):
    """One bounded A query to the assigned local service; no server code needed."""
    ident = secrets.randbits(16)
    question = b"".join(bytes([len(p)]) + p.encode("ascii")
                        for p in name.rstrip(".").split(".")) + b"\0"
    question += struct.pack("!2H", 1, 1)
    request = struct.pack("!6H", ident, 0, 1, 0, 0, 0) + question
    try:
        with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as client:
            client.settimeout(1.0)
            client.connect(("127.0.0.1", port))
            client.send(request)
            response = client.recv(4096)
        if len(response) < 12 + len(question) + 12:
            return False
        qid, flags, qd, an, ns, ar = struct.unpack_from("!6H", response)
        return (qid == ident and flags & 0x8000 and not flags & 0x0200
                and flags & 15 == 0 and qd == 1 and an == 1 and ns == 0
                and response[12:12+len(question)] == question)
    except (OSError, ValueError, struct.error):
        return False


def verify(port):
    for name in NAMES:
        if not positive(port, name):
            raise ValueError("Expected positive A reply unavailable: " + name)
    print("Three lab DNS controls replied; ready for Wireshark capture.")


def emit(port, window):
    start = time.monotonic()
    sent = 0
    for offset, name in schedule(window):
        time.sleep(max(0, start + offset - time.monotonic()))
        sent += 1
        if not positive(port, name):
            raise ValueError(f"Window incomplete after {sent} attempts; stop and preserve the capture, then check the fixture.")
    time.sleep(max(0, start + WINDOW_SECONDS - time.monotonic()))
    print("Window complete: 24 actual lookup attempts with positive replies. Stop and save the Wireshark capture.")
    print("Analyze captured packets, not this process output.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("verify", "emit"))
    parser.add_argument("--port", type=int, default=1053)
    parser.add_argument("--window", choices=("reference", "comparison"))
    args = parser.parse_args()
    if not 1024 <= args.port <= 65535:
        parser.error("use the assigned unprivileged port")
    if args.action == "emit" and not args.window:
        parser.error("emit requires --window")
    try:
        if args.action == "verify":
            verify(args.port)
        else:
            emit(args.port, args.window)
    except (OSError, ValueError) as exc:
        print("Pattern lab stopped: " + str(exc), file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
