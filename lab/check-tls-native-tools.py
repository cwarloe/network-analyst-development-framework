#!/usr/bin/env python3
"""Capture the real TLS comparison on a disposable Linux runner.

Only tcpdump needs sudo. The fixture, clients, and tshark run unprivileged.
No session secrets are supplied to the packet dissector.
"""
from pathlib import Path
import os
import socket
import subprocess
import tempfile
import time

from test_dns_live_labs import HOST, free_port, service
from test_tls_visibility_lab import NAME, curl_args


def run(args):
    env = dict(os.environ)
    env.pop("SSLKEYLOGFILE", None)
    return subprocess.run(args, check=True, capture_output=True, text=True,
                          timeout=15, env=env).stdout


def main():
    a, b = free_port(socket.SOCK_STREAM), free_port(socket.SOCK_STREAM)
    with tempfile.TemporaryDirectory() as d:
        temp = Path(d)
        cert, cap, log = temp / "public.pem", temp / "compare.pcap", temp / "capture.log"
        with service("tls-visibility-lab.py", "TLS fixture ready", "--cert", cert,
                     "--tls12-port", a, "--tls13-port", b):
            args = ["sudo", "-n", "timeout", "--signal=INT", "8s", "tcpdump",
                    "-i", "lo", "-n", "-U", "-s", "0", "-Z", run(["id", "-un"]).strip(),
                    "-w", str(cap), f"tcp and host {HOST} and (port {a} or port {b})"]
            with log.open("wb") as output:
                p = subprocess.Popen(args, stdout=output, stderr=subprocess.STDOUT)
                try:
                    limit = time.monotonic() + 5
                    while "listening on" not in log.read_text():
                        if p.poll() is not None or time.monotonic() >= limit:
                            raise RuntimeError("Capture not ready: " + log.read_text())
                        time.sleep(.05)
                    for port in (a, b):
                        assert "HTTP/1.1 200 OK" in run(curl_args(port, NAME, cert))
                    assert p.wait(timeout=10) in (0, 124), log.read_text()
                finally:
                    if p.poll() is None:
                        p.terminate()
                        try:
                            p.wait(timeout=3)
                        except subprocess.TimeoutExpired:
                            p.kill()
                            p.wait(timeout=3)
            base = ["tshark", "-n", "-r", str(cap), "-o", "tls.keylog_file:/dev/null",
                    "-d", f"tcp.port=={a},tls", "-d", f"tcp.port=={b},tls"]

            def rows(filt, *fields):
                cmd = base + ["-Y", filt, "-T", "fields"]
                for field in fields:
                    cmd += ["-e", field]
                return [line.split("\t") for line in run(cmd).splitlines()]

            for port, expected in ((a, "0x0303"), (b, "0x0304")):
                scope = f"tcp.port == {port}"
                hello = rows(f"{scope} && tls.handshake.type == 1", "tls.handshake.extensions_server_name")
                assert hello == [[NAME]], hello
                server = rows(f"{scope} && tls.handshake.type == 2",
                              "tls.handshake.version", "tls.handshake.extensions.supported_version")
                assert len(server) == 1, server
                legacy, selected = server[0]
                if port == a:
                    assert legacy == expected and not selected, server
                else:
                    assert legacy == "0x0303" and selected == expected, server
                cert_frames = rows(f"{scope} && tls.handshake.type == 11", "frame.number")
                assert bool(cert_frames) == (port == a), (port, cert_frames)
                assert rows(f"{scope} && (tls.record.content_type == 23 || tls.record.opaque_type == 23)", "frame.number")
                assert not rows(f"{scope} && http", "frame.number")
                print(f"Native TLS capture: {expected}; SNI {NAME}; "
                      f"clear certificate {'present' if cert_frames else 'not visible'}; no readable HTTP.")
    print("Both verified native HTTPS requests returned 200; packet visibility differs.")


if __name__ == "__main__":
    main()
