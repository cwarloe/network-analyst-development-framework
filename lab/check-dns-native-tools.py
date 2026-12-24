#!/usr/bin/env python3
"""Linux-only instructor regression: native dig, tcpdump, tshark.
Run on a disposable CI runner with passwordless sudo for tcpdump only.
No interface/system settings are changed and no external DNS is queried.
"""
from collections import Counter, defaultdict
from pathlib import Path
import os
import re
import shutil
import socket
import subprocess
import tempfile
import time

from test_dns_live_labs import HOST, command, free_port, service


def run(args, **kwargs):
    return subprocess.run(args, check=True, text=True, capture_output=True,
                          timeout=20, **kwargs).stdout


def dig(port, name, kind):
    return run(["dig", "@" + HOST, "-p", str(port), "+time=1", "+tries=1",
                "+norecurse", "+noedns", name + ".", kind])


def capture(port, window, temp):
    cap, log = temp / (window + ".pcap"), temp / (window + ".log")
    # Restrict the capture to the disposable fixture. tcpdump exits after exactly
    # 24 request/reply pairs; a missing packet becomes a failed readiness test.
    args = ["sudo", "-n", "timeout", "25s", "tcpdump", "-i", "lo", "-n", "-U", "-s", "0",
            "-c", "48", "-Z", os.environ.get("USER") or run(["id", "-un"]).strip(),
            "-w", str(cap), f"udp port {port} and host {HOST}"]
    with log.open("wb") as f:
        p = subprocess.Popen(args, stdout=f, stderr=subprocess.STDOUT)
        try:
            deadline = time.monotonic() + 5
            while "listening on" not in log.read_text():
                if p.poll() is not None or time.monotonic() >= deadline:
                    raise RuntimeError("Capture did not become ready: " + log.read_text())
                time.sleep(.05)
            run(command("dns-pattern-lab.py", "emit", "--window", window, "--port", port))
            if p.wait(timeout=10) != 0:
                raise RuntimeError("Capture failed: " + log.read_text())
        finally:
            if p.poll() is None:
                # The elevated timeout bounds the capture even on failure.
                p.terminate()
                try:
                    p.wait(timeout=3)
                except subprocess.TimeoutExpired:
                    p.kill()
                    p.wait(timeout=3)
    fields = ["frame.time_epoch", "dns.qry.name", "dns.id", "udp.srcport", "udp.dstport"]
    result = {}
    for qr in (0, 1):
        mod = ["tshark", "-n", "-r", str(cap), "-d", f"udp.port=={port},dns",
               "-Y", f"dns.flags.response == {qr}", "-T", "fields"]
        for field in fields:
            mod += ["-e", field]
        rows = [line.split("\t") for line in run(mod).splitlines()]
        if len(rows) != 24 or any(len(row) != 5 for row in rows):
            raise AssertionError(f"{window} QR {qr}: expected 24 complete DNS rows")
        result[qr] = rows
    queries = Counter((n, ident, src, dst) for _, n, ident, src, dst in result[0])
    replies = Counter((n, ident, dst, src) for _, n, ident, src, dst in result[1])
    assert queries == replies, "unmatched DNS exchange"
    counts = Counter(n for _, n, _, _, _ in result[0])
    assert counts == Counter({n + ".training.test": 8 for n in ("portal", "archive", "control")}), counts
    times = defaultdict(list)
    for stamp, name, *_ in result[0]:
        times[name].append(float(stamp))
    return {name: [b - a for a, b in zip(values, values[1:])]
            for name, values in times.items()}


def main():
    for tool in ("dig", "tshark", "tcpdump", "sudo"):
        if not shutil.which(tool):
            raise SystemExit(f"Missing required native tool: {tool}")
    port = free_port(socket.SOCK_DGRAM)
    with service("dns-failure-lab.py", "fixture ready", "--port", port):
        for name, kind, code, answer in [
            ("portal.training.test", "A", "NOERROR", "192.0.2.10"),
            ("archive.training.test", "AAAA", "NOERROR", None),
            ("archive.training.test", "A", "NOERROR", "192.0.2.20"),
            ("missing.training.test", "A", "NXDOMAIN", None),
            ("reports.training.test", "A", "SERVFAIL", None),
        ]:
            out = dig(port, name, kind)
            assert "status: " + code in out, out
            if answer:
                assert answer in out, out
            if kind == "AAAA" or code == "NXDOMAIN":
                assert re.search(r"ANSWER: 0, AUTHORITY: 1", out), out
        try:
            dig(port, "backup.training.test", "A")
        except subprocess.CalledProcessError as e:
            assert "timed out" in (e.stdout + e.stderr).lower() or "no servers could be reached" in (e.stdout + e.stderr).lower()
        else:
            raise AssertionError("Expected dig timeout, not a DNS response")
        print("Native dig: positive, NODATA, NXDOMAIN, SERVFAIL and timeout verified.")
        with tempfile.TemporaryDirectory() as d:
            temp = Path(d)
            a = capture(port, "reference", temp)
            b = capture(port, "comparison", temp)
            name = "control.training.test"
            assert all(.5 < gap < 1.6 for gap in a[name]), a[name]
            assert max(b[name]) > 3 and min(b[name]) < .6, b[name]
            print("Native tcpdump/tshark: 24 matched exchanges per window, 8 queries per name.")
            print("Measured control gaps (seconds):", a[name], b[name])


if __name__ == "__main__":
    main()
