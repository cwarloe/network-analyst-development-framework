#!/usr/bin/env python3
"""Capture real fixture requests and verify their packet evidence in tshark."""
from collections import Counter
from pathlib import Path
import subprocess
import tempfile
import time

from test_dns_live_labs import HOST, service
from test_handoff_lab import CASES, ports, request


def run(args):
    return subprocess.run(args, capture_output=True, check=True, text=True, timeout=10).stdout


def main():
    assigned = {case: ports() for case in ("a", "b")}
    with tempfile.TemporaryDirectory() as directory:
        for (case, phase), (primary, secondary) in CASES.items():
            a, b = assigned[case]
            pcap = Path(directory) / f"{case}-{phase}.pcap"
            log = pcap.with_suffix(".log")
            with service("handoff-lab.py", "Handoff fixture ready", "--case", case,
                         "--phase", phase, "--primary-port", a, "--secondary-port", b):
                with log.open("wb") as output:
                    proc = subprocess.Popen(
                        ["sudo", "-n", "timeout", "--signal=INT", "6s", "tcpdump",
                         "-i", "lo", "-n", "-U", "-s", "0", "-Z", run(["id", "-un"]).strip(),
                         "-w", str(pcap), f"host {HOST} and (tcp port {a} or tcp port {b})"],
                        stdout=output, stderr=subprocess.STDOUT)
                    try:
                        deadline = time.monotonic() + 4
                        while "listening on" not in log.read_text():
                            if proc.poll() is not None or time.monotonic() >= deadline:
                                raise RuntimeError(log.read_text())
                            time.sleep(.04)
                        assert (request(a, "work"), request(b, "work"), request(b, "control")) == (
                            primary, secondary, 200)
                        assert proc.wait(timeout=8) in (0, 124), log.read_text()
                    finally:
                        if proc.poll() is None:
                            proc.terminate()
                            proc.wait(timeout=3)
            base = ["tshark", "-n", "-r", str(pcap), "-d", f"tcp.port=={a},http",
                    "-d", f"tcp.port=={b},http"]
            rows = run(base + ["-Y", "http.response.code", "-T", "fields",
                               "-e", "tcp.srcport", "-e", "http.response.code"])
            actual = Counter(tuple(map(int, line.split("\t"))) for line in rows.splitlines())
            expected = Counter([(b, secondary), (b, 200)] + ([(a, primary)] if primary else []))
            assert actual == expected, (case, phase, actual, expected)
            if not primary:
                rst = run(base + ["-Y", f"tcp.srcport == {a} && tcp.flags.reset == 1",
                                  "-T", "fields", "-e", "frame.number"])
                assert rst.strip(), "no captured TCP refusal"
            print(f"{case}/{phase}: packet HTTP response counts {dict(actual)}; "
                  f"primary refusal checked={not primary}")


if __name__ == "__main__":
    main()
