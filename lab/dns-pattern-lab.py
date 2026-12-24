#!/usr/bin/env python3
"""D3.2: bounded DNS timing exercise using real UDP exchanges on IPv4 loopback.

Requires dns-failure-lab.py beside this script and its D2.3 service running.
Generates ordinary A lookups only, no external traffic or payload transfer.
CSV records actual client probe observations, not captured packet timestamps.
"""
import argparse
import csv
from datetime import datetime, timezone
import importlib.util
from pathlib import Path
import socket
import struct
import sys
import time

NAMES = ("portal.training.test.", "archive.training.test.", "control.training.test.")
WINDOW_SECONDS = 8
FIELDS = ("window", "probe_started_utc", "probe_elapsed_s", "query_name",
          "query_type", "resolver", "port", "response_code", "answer_count",
          "probe_duration_ms", "outcome")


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


def observe(dns, port, name, start, window):
    now = time.monotonic()
    stamp = datetime.now(timezone.utc).isoformat()
    code, answers, outcome = "", "", "no matching reply"
    try:
        result = dns.query(port, name, dns.A)
        if result is not None:
            code, answers = result[:2]
            outcome = "reply received"
    except (OSError, ValueError, struct.error):
        outcome = "probe error"
    return {"window": window, "probe_started_utc": stamp,
            "probe_elapsed_s": f"{now-start:.6f}", "query_name": name,
            "query_type": "A", "resolver": dns.HOST, "port": port,
            "response_code": code, "answer_count": answers,
            "probe_duration_ms": f"{(time.monotonic()-now)*1000:.3f}",
            "outcome": outcome}


def positive(row):
    return row["outcome"] == "reply received" and row["response_code"] == 0 and row["answer_count"] == 1


def verify(dns, port):
    start = time.monotonic()
    for name in NAMES:
        row = observe(dns, port, name, start, "preflight")
        if not positive(row):
            raise ValueError("Expected positive A reply unavailable: " + name)
    print("Three lab DNS controls replied; ready for timing exercise.")


def collect(dns, port, window, output):
    # Exclusive create prevents silently replacing learner evidence.
    with output.open("x", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=FIELDS)
        writer.writeheader()
        start = time.monotonic()
        all_positive = True
        for offset, name in schedule(window):
            time.sleep(max(0, start + offset - time.monotonic()))
            row = observe(dns, port, name, start, window)
            writer.writerow(row)
            handle.flush()
            if not positive(row):
                all_positive = False
                break  # avoid sending additional traffic if the fixture is not ready
        if all_positive:
            time.sleep(max(0, start + WINDOW_SECONDS - time.monotonic()))
    if not all_positive:
        raise ValueError("Window incomplete; preserve the partial CSV, check the fixture, and use a new filename.")
    print(f"Wrote 24 real client observations to {output}; planned window {WINDOW_SECONDS} seconds.")
    print("Check measured times. This is a controlled observation window, not an operational baseline.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("verify", "collect"))
    parser.add_argument("--port", type=int, default=1053)
    parser.add_argument("--window", choices=("reference", "comparison"))
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    if not 1024 <= args.port <= 65535:
        parser.error("use the assigned unprivileged port")
    if args.action == "collect" and (not args.window or not args.output):
        parser.error("collect requires --window and --output")
    try:
        dns = load_fixture()
        if args.action == "verify":
            verify(dns, args.port)
        else:
            collect(dns, args.port, args.window, args.output)
    except (OSError, ValueError) as exc:
        print("Pattern lab stopped: " + str(exc), file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
