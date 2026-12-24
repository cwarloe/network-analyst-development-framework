#!/usr/bin/env python3
"""D3.2: bounded DNS timing exercise using real UDP exchanges on IPv4 loopback.

Requires dns-failure-lab.py beside this script and its D2.3 service running.
Generates ordinary A lookups only, no external traffic or payload transfer.
Capture the emitted traffic with Wireshark. No learner CSV or output dataset.
"""
import argparse
import importlib.util
from pathlib import Path
import struct
import sys
import time

NAMES = ("portal.training.test.", "archive.training.test.", "control.training.test.")
WINDOW_SECONDS = 8


def load_fixture():
    sys.dont_write_bytecode = True
    spec = importlib.util.spec_from_file_location(
        "nadf_dns_fixture", Path(__file__).with_name("dns-failure-lab.py"))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def schedule(window):
    # Identical counts, unlike temporal distribution for one name.
    times = [(i + .1, NAMES[0]) for i in range(8)]
    times += [(i + .4, NAMES[1]) for i in range(8)]
    offsets = ([i + .7 for i in range(8)] if window == "reference"
               else [.55, .75, .95, 1.15, 5.55, 5.75, 5.95, 6.15])
    times += [(t, NAMES[2]) for t in offsets]
    return sorted(times)


def positive(dns, port, name):
    try:
        result = dns.query(port, name, dns.A)
    except (OSError, ValueError, struct.error):
        return False
    return result is not None and result[:3] == (0, 1, 0)


def verify(dns, port):
    for name in NAMES:
        if not positive(dns, port, name):
            raise ValueError("Expected positive A reply unavailable: " + name)
    print("Three lab DNS controls replied; ready for Wireshark capture.")


def emit(dns, port, window):
    start = time.monotonic()
    sent = 0
    for offset, name in schedule(window):
        time.sleep(max(0, start + offset - time.monotonic()))
        sent += 1
        if not positive(dns, port, name):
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
        dns = load_fixture()
        if args.action == "verify":
            verify(dns, args.port)
        else:
            emit(dns, args.port, args.window)
    except (OSError, ValueError) as exc:
        print("Pattern lab stopped: " + str(exc), file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
