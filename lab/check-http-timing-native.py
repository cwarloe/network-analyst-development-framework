#!/usr/bin/env python3
"""Capture actual curl exchanges, inspect their TCP payload timing with tshark."""
from pathlib import Path
import socket
import subprocess
import tempfile
import time

from test_dns_live_labs import HOST, free_port, service
from test_http_timing_lab import EXPECTED, native_request, assert_timings


def run(args):
    return subprocess.run(args, capture_output=True, check=True, text=True, timeout=15).stdout


def main():
    port = free_port(socket.SOCK_STREAM)
    with tempfile.TemporaryDirectory() as d:
        cap, log = Path(d) / "timing.pcap", Path(d) / "tcpdump.log"
        with service("http-timing-lab.py", "HTTP timing fixture ready", "--port", port):
            args = ["sudo", "-n", "timeout", "--signal=INT", "12s", "tcpdump",
                    "-i", "lo", "-n", "-U", "-s", "0", "-Z", run(["id", "-un"]).strip(),
                    "-w", str(cap), f"host {HOST} and tcp port {port}"]
            with log.open("wb") as out:
                capture = subprocess.Popen(args, stdout=out, stderr=subprocess.STDOUT)
                try:
                    until = time.monotonic() + 5
                    while "listening on" not in log.read_text():
                        if capture.poll() is not None or time.monotonic() >= until:
                            raise RuntimeError(log.read_text())
                        time.sleep(.04)
                    for path, before, body in EXPECTED:
                        measured = native_request(port, path)
                        assert_timings(measured, before, body)
                        print(f"{path}: curl connect/first/total = {measured}")
                    assert capture.wait(timeout=15) in (0, 124), log.read_text()
                finally:
                    if capture.poll() is None:
                        capture.terminate()
                        capture.wait(timeout=3)

        # Payload rather than reassembled HTTP response field: Wireshark can
        # place the latter at the last segment. Measure actual arrival times.
        fields = ["tcp.stream", "frame.time_relative", "tcp.srcport", "tcp.payload"]
        command = ["tshark", "-n", "-r", str(cap), "-Y", "tcp.len > 0", "-T", "fields"]
        for field in fields:
            command += ["-e", field]
        streams = {}
        for line in run(command).splitlines():
            stream, stamp, src, payload = line.split("\t")
            streams.setdefault(stream, []).append((float(stamp), int(src),
                                                   bytes.fromhex(payload.replace(":", ""))))
        assert len(streams) == len(EXPECTED), streams
        by_path = {}
        for stream, rows in streams.items():
            req = [(stamp, data) for stamp, src, data in rows if src != port and data.startswith(b"GET ")]
            assert len(req) == 1, rows
            when, data = req[0]
            path = data.split(b" ")[1].decode()
            assert path not in by_path, path
            server = [(stamp, payload) for stamp, src, payload in rows if src == port]
            # TCP byte ranges can coalesce. Identify header start and final
            # marker by the segments that contain them in this bounded lab.
            first = [stamp for stamp, data in server if data.startswith(b"HTTP/1.1 200")]
            last = [stamp for stamp, data in server if b"part-two\n" in data]
            assert len(first) == len(last) == 1, server
            assert "part-one\npart-two\n" in b"".join(data for _, data in server).decode()
            by_path[path] = (first[0]-when, last[0]-first[0])
        assert set(by_path) == {path for path, _, _ in EXPECTED}
        for path, before, body in EXPECTED:
            header_gap, body_gap = by_path[path]
            assert_timings((0, header_gap, header_gap + body_gap), before, body)
            print(f"{path}: capture GET-to-first-response={header_gap:.3f}s, first-to-final-marker={body_gap:.3f}s")


if __name__ == "__main__":
    main()
