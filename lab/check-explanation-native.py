#!/usr/bin/env python3
"""Generate and verify two native practice PCAPs from benign loopback traffic."""
import argparse
from collections import Counter
from pathlib import Path
import socket
import subprocess
import tempfile
import time

from test_dns_live_labs import command, free_port, service, HOST

# Independent evidence expectations, not imported from fixture implementation.
EXPECTED = {
    "a": ("pulse.diag.training.test", "heartbeat.ops.training.test", "docs.warehouse.training.test", 202),
    "b": ("sync.facility.training.test", "heartbeat.maintenance.training.test", "sync.facility.training.test", 403),
}


def run(args, timeout=15):
    return subprocess.run(args, capture_output=True, check=True, text=True, timeout=timeout).stdout


def inspect(pcap, port, case):
    primary, control, report, status = EXPECTED[case]
    base = ["tshark", "-n", "-r", str(pcap), "-d", f"tcp.port=={port},http"]
    lines = run(base + ["-Y", "http.request", "-T", "fields", "-e", "tcp.stream",
                        "-e", "http.request.method", "-e", "http.host", "-e", "http.request.uri"])
    requests = {}
    for line in lines.splitlines():
        stream, method, host, uri = line.split("\t")
        assert stream not in requests, line
        requests[stream] = (method, host, uri)
    expected = Counter({("GET", primary, "/check"): 3, ("GET", control, "/health"): 3,
                        ("POST", report, "/report"): 1})
    assert Counter(requests.values()) == expected, (case, requests, expected)
    lines = run(base + ["-Y", "http.response", "-T", "fields", "-e", "tcp.stream",
                        "-e", "http.response.code"])
    responses = dict(line.split("\t") for line in lines.splitlines())
    assert set(responses) == set(requests), (case, responses, requests)
    for stream, (method, _, _) in requests.items():
        assert int(responses[stream]) == (status if method == "POST" else 200)
    print(f"{case}: 7 native HTTP request/response streams; POST status {status}; "
          f"same reported host as primary check={primary == report}")


def verify_story():
    """Confirm the common naming evidence in the committed story PCAP."""
    pcap = Path(__file__).resolve().parents[1] / "assets/pcaps/07-suspicious.pcap"
    base = ["tshark", "-n", "-r", str(pcap)]
    rows = run(base + ["-Y", 'http.request.method == "GET"', "-T", "fields",
                       "-e", "ip.dst", "-e", "http.host"])
    assert Counter(tuple(row.split("\t")) for row in rows.splitlines()) == Counter({
        ("198.51.100.60", "cdn-metrics.example"): 11,
        ("198.51.100.70", "updates.harrowmere-group.example"): 9,
    })
    rows = run(base + ["-Y", "dns.flags.response == 0 && dns.qry.type == 16",
                       "-T", "fields", "-e", "ip.dst", "-e", "dns.qry.name"])
    questions = [row.split("\t") for row in rows.splitlines()]
    assert len(questions) == 40
    assert len({name for _, name in questions}) == 40
    assert all(ip == "198.51.100.80" and name.endswith(".sync.cdn-metrics.example")
               for ip, name in questions)
    # A partial HTTP upload may not reassemble into a request row. Check the
    # actual request-header payload rather than requiring an HTTP response.
    rows = run(base + ["-Y", 'ip.dst == 198.51.100.90 && tcp contains "POST "',
                       "-T", "fields", "-e", "tcp.payload"])
    assert any(b"POST /upload/session HTTP/1.1" in bytes.fromhex(row.replace(":", ""))
               and b"Host: cdn-metrics.example" in bytes.fromhex(row.replace(":", ""))
               for row in rows.splitlines())
    print("Story: 11 and 9 GETs, 40 named TXT questions, and shared-name POST header verified")


def capture_case(directory, case):
    port = free_port(socket.SOCK_STREAM)
    pcap = directory / f"comparison-{case}.pcap"
    with tempfile.TemporaryDirectory() as scratch:
        log = Path(scratch) / "tcpdump.log"
        with service("explanation-lab.py", "Explanation fixture ready", "--case", case, "--port", port):
            with log.open("wb") as out:
                proc = subprocess.Popen(
                    ["sudo", "-n", "timeout", "--signal=INT", "8s", "tcpdump",
                     "-i", "lo", "-n", "-U", "-s", "0", "-Z", run(["id", "-un"]).strip(),
                     "-w", str(pcap), f"host {HOST} and tcp port {port}"],
                    stdout=out, stderr=subprocess.STDOUT)
                try:
                    deadline = time.monotonic() + 4
                    while "listening on" not in log.read_text():
                        if proc.poll() is not None or time.monotonic() >= deadline:
                            raise RuntimeError(log.read_text())
                        time.sleep(.04)
                    run(command("explanation-lab.py", "emit", "--case", case, "--port", port))
                    assert proc.wait(timeout=10) in (0, 124), log.read_text()
                finally:
                    if proc.poll() is None:
                        proc.terminate()
                        proc.wait(timeout=3)
    inspect(pcap, port, case)
    print(f"{pcap.name}: authorized local TCP {port}; retained for instructor distribution")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, required=True, help="new empty output directory")
    args = parser.parse_args()
    verify_story()
    args.out.mkdir(parents=True, exist_ok=False)
    for case in EXPECTED:
        capture_case(args.out, case)


if __name__ == "__main__":
    main()
