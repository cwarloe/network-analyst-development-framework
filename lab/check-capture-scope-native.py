#!/usr/bin/env python3
"""Real same-window loopback capture scope regression on a disposable CI runner."""
from contextlib import ExitStack, contextmanager
from pathlib import Path
import socket
import subprocess
import tempfile
import time

from test_dns_live_labs import HOST, free_port, service


def run(args):
    return subprocess.run(args, capture_output=True, check=True, text=True, timeout=10).stdout


@contextmanager
def capture(path, filt, user):
    log = path.with_suffix(".log")
    with log.open("wb") as out:
        proc = subprocess.Popen(
            ["sudo", "-n", "timeout", "--signal=INT", "8s", "tcpdump",
             "-i", "lo", "-n", "-U", "-s", "0", "-Z", user, "-w", str(path), filt],
            stdout=out, stderr=subprocess.STDOUT)
        try:
            deadline = time.monotonic() + 5
            while "listening on" not in log.read_text():
                if proc.poll() is not None or time.monotonic() >= deadline:
                    raise RuntimeError(log.read_text())
                time.sleep(.05)
            yield
            assert proc.wait(timeout=10) in (0, 124), log.read_text()
        finally:
            if proc.poll() is None:
                proc.terminate()
                proc.wait(timeout=5)


def main():
    dns, http = free_port(socket.SOCK_DGRAM), free_port(socket.SOCK_STREAM)
    user = run(["id", "-un"]).strip()
    with tempfile.TemporaryDirectory() as tmp:
        with service("dns-http-lab.py", "D3.1 listening",
                     "--dns-port", dns, "--http-port", http):
            for name, expected_dns, expected_http, narrow_protocol in [
                ("catalog", "0", "200", "dns"),
                ("orders", "0", "503", "dns"),
                ("reports", "3", "200", "http"),
            ]:
                wide = Path(tmp) / (name + "-wide.pcap")
                narrow = Path(tmp) / (name + "-narrow.pcap")
                restricted = f"udp port {dns}" if narrow_protocol == "dns" else f"tcp port {http}"
                with ExitStack() as stack:
                    stack.enter_context(capture(wide, f"host {HOST} and (udp port {dns} or tcp port {http})", user))
                    stack.enter_context(capture(narrow, f"host {HOST} and {restricted}", user))
                    fqdn = name + ".training.test"
                    answer = run(["dig", "@" + HOST, "-p", str(dns), fqdn + ".", "A",
                                  "+time=1", "+tries=1"])
                    assert ("status: NXDOMAIN" if expected_dns == "3" else "status: NOERROR") in answer
                    status = run(["curl", "--disable", "--noproxy", "*", "--max-time", "5",
                                  "--resolve", f"{fqdn}:{http}:{HOST}", "-sS", "-o", "/dev/null",
                                  "-w", "%{http_code}", f"http://{fqdn}:{http}/health"])
                    assert status == expected_http

                def rows(path, filt, field):
                    return run(["tshark", "-n", "-r", str(path), "-d", f"udp.port=={dns},dns",
                                "-d", f"tcp.port=={http},http", "-Y", filt, "-T", "fields",
                                "-e", field]).splitlines()

                assert rows(wide, "dns.flags.response == 0", "dns.qry.name") == [fqdn]
                assert rows(wide, "dns.flags.response == 1", "dns.flags.rcode") == [expected_dns]
                assert rows(wide, "http.request", "http.request.method") == ["GET"]
                assert rows(wide, "http.response", "http.response.code") == [expected_http]
                if narrow_protocol == "dns":
                    assert rows(narrow, "dns.flags.response == 1", "dns.flags.rcode") == [expected_dns]
                    assert not rows(narrow, f"tcp.port == {http}", "frame.number")
                else:
                    assert rows(narrow, "http.response", "http.response.code") == [expected_http]
                    assert not rows(narrow, f"udp.port == {dns}", "frame.number")
                print(f"{name}: broad DNS rcode={expected_dns}, HTTP={expected_http}; "
                      f"narrow retains {narrow_protocol} only")


if __name__ == "__main__":
    main()
