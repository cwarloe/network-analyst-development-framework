#!/usr/bin/env python3
"""Disposable Linux runner: native dig/curl, tcpdump and tshark on loopback."""
from collections import Counter
from pathlib import Path
import subprocess
import tempfile
import time

from test_dns_live_labs import HOST, service
from test_layered_service_lab import CASES, ports, native_curl


def run(args):
    return subprocess.run(args, check=True, capture_output=True, text=True, timeout=15).stdout


def main():
    udp, tcp, closed = ports()
    with tempfile.TemporaryDirectory() as d:
        temp = Path(d)
        cert, cap, log = temp / "public.pem", temp / "layered.pcap", temp / "capture.log"
        with service("layered-service-lab.py", "Layered fixture ready", "--cert", cert,
                     "--dns-port", udp, "--tls-port", tcp, "--closed-port", closed):
            args = ["sudo", "-n", "timeout", "--signal=INT", "10s", "tcpdump", "-i", "lo",
                    "-n", "-U", "-s", "0", "-Z", run(["id", "-un"]).strip(), "-w", str(cap),
                    f"host {HOST} and (udp port {udp} or tcp port {tcp} or tcp port {closed})"]
            with log.open("wb") as output:
                p = subprocess.Popen(args, stdout=output, stderr=subprocess.STDOUT)
                try:
                    limit = time.monotonic() + 5
                    while "listening on" not in log.read_text():
                        if p.poll() is not None or time.monotonic() >= limit:
                            raise RuntimeError("Capture not ready: " + log.read_text())
                        time.sleep(.05)
                    for short, rcode, exitcode, status in CASES:
                        name = short + ".training.test"
                        reply = run(["dig", "+time=1", "+tries=1", "+noedns", "+norecurse",
                                     "@" + HOST, "-p", str(udp), name + ".", "A"])
                        assert ("status: NXDOMAIN" if rcode else "status: NOERROR") in reply, reply
                        curl = native_curl(cert, name, closed if short == "schedule" else tcp)
                        assert curl.returncode == exitcode and curl.stdout.splitlines()[-1] == status, curl
                        print(f"{name}: DNS rcode {rcode}, curl exit {exitcode}, HTTP {status}")
                    assert p.wait(timeout=12) in (0, 124), log.read_text()
                finally:
                    if p.poll() is None:
                        p.terminate()
                        p.wait(timeout=3)
            base = ["tshark", "-n", "-r", str(cap), "-o", "tls.keylog_file:/dev/null",
                    "-d", f"udp.port=={udp},dns", "-d", f"tcp.port=={tcp},tls"]

            def rows(filt, *fields):
                cmd = base + ["-Y", filt, "-T", "fields"]
                for field in fields:
                    cmd += ["-e", field]
                return [tuple(line.split("\t")) for line in run(cmd).splitlines()]

            observed = rows("dns.flags.response == 1", "dns.qry.name", "dns.flags.rcode", "dns.a")
            expected = [(n + ".training.test", str(r), "" if r else HOST) for n, r, _, _ in CASES]
            assert Counter(observed) == Counter(expected), observed
            requests = rows("dns.flags.response == 0", "dns.qry.name")
            assert Counter(requests) == Counter((n,) for n, _, _ in expected), requests
            assert rows(f"tcp.dstport == {closed} && tcp.flags.syn == 1 && tcp.flags.ack == 0", "frame.number")
            assert rows(f"tcp.srcport == {closed} && tcp.flags.reset == 1", "frame.number")
            assert not rows(f"tcp.port == {closed} && tls", "frame.number")
            sni = rows(f"tcp.dstport == {tcp} && tls.handshake.type == 1",
                       "tls.handshake.extensions_server_name")
            assert Counter(sni) == Counter((n + ".training.test",) for n, _, _, _ in CASES if n != "schedule"), sni
            assert rows(f"tcp.port == {tcp} && tls.handshake.type == 2", "frame.number")
            assert not rows(f"tcp.port == {tcp} && http", "frame.number")
            print("Native capture: five DNS request/reply pairs, closed-port SYN/reset, four TLS ClientHello names; no readable HTTP without keys.")


if __name__ == "__main__":
    main()
