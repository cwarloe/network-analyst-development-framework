#!/usr/bin/env python3
"""Capture the staged lesson workloads and verify conversation evidence with tshark."""
from collections import Counter
from pathlib import Path
import socket
import subprocess
import tempfile
import time

from test_dns_live_labs import HOST, command, free_port, service

EXPECTED = {
    "a": ("inventory.training.test", "/stock/current", 503, "Stock list temporarily unavailable.", 1),
    "b": ("dispatch.training.test", "/dispatch/jobs/42", 200, '"state":"awaiting_pickup"', 2),
}


def run(args, timeout=15):
    return subprocess.run(args, check=True, capture_output=True, text=True, timeout=timeout).stdout


def inspect(pcap, port, case):
    host, uri, status, body, health_count = EXPECTED[case]
    base = ["tshark", "-n", "-r", str(pcap), "-d", f"tcp.port=={port},http"]

    def rows(condition, *names):
        args = base + ["-Y", condition, "-T", "fields"]
        for name in names:
            args += ["-e", name]
        return [tuple(line.split("\t")) for line in run(args).splitlines()]

    requests = rows("http.request", "tcp.stream", "http.host", "http.request.uri")
    assert Counter((h, u) for _, h, u in requests) == Counter({(host, "/health"): health_count, (host, uri): 1}), requests
    responses = dict(rows("http.response", "tcp.stream", "http.response.code"))
    assert set(responses) == {s for s, _, _ in requests}, responses
    for stream, _, path in requests:
        assert int(responses[stream]) == (status if path == uri else 200)
        assert rows(f"tcp.stream=={stream} && tcp.flags.syn==1 && tcp.flags.ack==0", "frame.number")
        assert rows(f"tcp.stream=={stream} && tcp.flags.syn==1 && tcp.flags.ack==1", "frame.number")
        assert rows(f"tcp.stream=={stream} && tcp.flags.fin==1", "frame.number")
        if path == uri:
            followed = run(base + ["-q", "-z", f"follow,tcp,ascii,{stream}"])
            assert body in followed, followed
    print(f"{case}: {len(requests)} streams, HTTP status and response body, SYN/SYN-ACK and FIN verified")


def main():
    with tempfile.TemporaryDirectory() as scratch:
        root = Path(scratch)
        user = run(["id", "-un"]).strip()
        for case in EXPECTED:
            port = free_port(socket.SOCK_STREAM)
            pcap, log = root / f"conversation-{case}.pcap", root / f"{case}.log"
            with service("conversation-practice.py", "Conversation fixture ready", "--case", case, "--port", port):
                with log.open("wb") as out:
                    proc = subprocess.Popen(["sudo", "-n", "timeout", "--signal=INT", "6s", "tcpdump",
                                             "-i", "lo", "-n", "-U", "-s", "0", "-Z", user,
                                             "-w", str(pcap), f"host {HOST} and tcp port {port}"],
                                            stdout=out, stderr=subprocess.STDOUT)
                    try:
                        deadline = time.monotonic() + 4
                        while "listening on" not in log.read_text():
                            if proc.poll() is not None or time.monotonic() >= deadline:
                                raise RuntimeError(log.read_text())
                            time.sleep(.04)
                        run(command("conversation-practice.py", "emit", "--case", case, "--port", port))
                        assert proc.wait(timeout=10) in (0, 124), log.read_text()
                    finally:
                        if proc.poll() is None:
                            proc.terminate()
                            proc.wait(timeout=3)
            inspect(pcap, port, case)


if __name__ == "__main__":
    main()
