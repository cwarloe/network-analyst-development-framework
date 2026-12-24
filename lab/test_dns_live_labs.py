"""Exercise the generic lab fixtures over real loopback UDP/TCP sockets.

These are instructor-side readiness regressions, not learner assessments or
a replacement for Wireshark/Security Onion deployment tests.
"""
from collections import Counter, defaultdict
from contextlib import contextmanager
from datetime import datetime
from pathlib import Path
import re
import shutil
import socket
import struct
import subprocess
import sys
import tempfile
import time
import unittest

HERE = Path(__file__).resolve().parent
HOST = "127.0.0.1"


def free_port(kind):
    with socket.socket(socket.AF_INET, kind) as sock:
        sock.bind((HOST, 0))
        return sock.getsockname()[1]


def command(name, *args):
    return [sys.executable, str(HERE / name), *map(str, args)]


@contextmanager
def service(script, ready, *args):
    with tempfile.TemporaryDirectory() as d:
        log = Path(d) / "server.log"
        with log.open("wb") as output:
            child = subprocess.Popen(command(script, "serve", *args),
                                     stdout=output, stderr=subprocess.STDOUT)
            try:
                limit = time.monotonic() + 5
                while time.monotonic() < limit:
                    if child.poll() is not None:
                        raise AssertionError(log.read_text())
                    if ready in log.read_text():
                        break
                    time.sleep(.03)
                else:
                    raise AssertionError("Service did not start: " + log.read_text())
                yield log
            finally:
                if child.poll() is None:
                    child.terminate()
                    try:
                        child.wait(timeout=3)
                    except subprocess.TimeoutExpired:
                        child.kill()
                        child.wait(timeout=3)


def request(port, name, qtype=1, timeout=.5):
    """Independent small DNS client for readiness; no fixture imports."""
    question = b"".join(bytes([len(p)]) + p.encode("ascii")
                        for p in name.rstrip(".").split(".")) + b"\0"
    question += struct.pack("!HH", qtype, 1)
    ident = 0x91A7
    packet = struct.pack("!6H", ident, 0, 1, 0, 0, 0) + question
    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as sock:
        sock.settimeout(timeout)
        sock.sendto(packet, (HOST, port))
        try:
            data, peer = sock.recvfrom(4096)
        except socket.timeout:
            return None
    assert peer == (HOST, port)
    rid, flags, qd, an, ns, ar = struct.unpack_from("!6H", data)
    assert rid == ident and flags & 0x8000 and qd == 1 and ar == 0
    assert not flags & 0x0080, "fixture must not offer recursion"
    assert data[12:12+len(question)] == question
    return (flags & 15, an, ns, data[12+len(question):])


class LiveLabs(unittest.TestCase):
    def test_dns_response_cases_and_exclusive_bind(self):
        port = free_port(socket.SOCK_DGRAM)
        with service("dns-failure-lab.py", "fixture ready", "--port", port):
            cases = [
                ("portal.training.test.", 1, (0, 1, 0), "192.0.2.10"),
                ("archive.training.test.", 28, (0, 0, 1), None),
                ("archive.training.test.", 1, (0, 1, 0), "192.0.2.20"),
                ("missing.training.test.", 1, (3, 0, 1), None),
                ("reports.training.test.", 1, (2, 0, 0), None),
                ("backup.training.test.", 1, None, None),
                ("control.training.test.", 1, (0, 1, 0), "192.0.2.30"),
                ("outside.test.", 1, (5, 0, 0), None),
            ]
            for name, qtype, expected, addr in cases:
                with self.subTest(name=name, qtype=qtype):
                    result = request(port, name, qtype)
                    self.assertEqual(result[:3] if result is not None else None, expected)
                    if addr:
                        # Compressed name, A, IN, TTL 60, length 4, IPv4.
                        self.assertEqual(result[3], b"\xc0\x0c" +
                                         struct.pack("!HHIH", 1, 1, 60, 4) +
                                         socket.inet_aton(addr))
            duplicate = subprocess.run(command("dns-failure-lab.py", "serve", "--port", port),
                                       capture_output=True, timeout=3)
            self.assertNotEqual(duplicate.returncode, 0)
            self.assertEqual(request(port, "portal.training.test.")[:3], (0, 1, 0))
        self.assertIsNone(request(port, "portal.training.test.", timeout=.15))

    @unittest.skipUnless(shutil.which("curl"), "native curl unavailable")
    def test_independent_dns_and_http_cases_using_native_curl(self):
        udp, tcp = free_port(socket.SOCK_DGRAM), free_port(socket.SOCK_STREAM)
        with service("dns-http-lab.py", "D3.1 listening",
                     "--dns-port", udp, "--http-port", tcp):
            for name, expected_dns, expected_http in [
                ("orders", (0, 1, 0), 503),
                ("catalog", (0, 1, 0), 200),
                ("reports", (3, 0, 1), 200),
            ]:
                fqdn = name + ".training.test"
                self.assertEqual(request(udp, fqdn)[:3], expected_dns)
                p = subprocess.run(["curl", "--noproxy", "*", "--max-time", "3",
                                    "--resolve", f"{fqdn}:{tcp}:{HOST}",
                                    "-sS", "-o", "-", "-w", "\n%{http_code}",
                                    f"http://{fqdn}:{tcp}/health"],
                                   capture_output=True, text=True, timeout=5)
                self.assertEqual(p.returncode, 0, p.stderr)
                self.assertEqual(p.stdout.splitlines()[-1], str(expected_http))

    def test_timing_workloads_real_queries_and_no_learner_dataset(self):
        port = free_port(socket.SOCK_DGRAM)
        with service("dns-failure-lab.py", "fixture ready", "--port", port) as log:
            groups = {}
            for window in ("reference", "comparison"):
                old = log.read_text().splitlines()
                with tempfile.TemporaryDirectory() as cwd:
                    # The learner gets the bounded launcher alone, not the server code.
                    launcher = Path(cwd) / "dns-pattern-lab.py"
                    shutil.copyfile(HERE / launcher.name, launcher)
                    p = subprocess.run([sys.executable, str(launcher), "emit", "--window", window,
                                        "--port", str(port)], cwd=cwd, capture_output=True,
                                       text=True, timeout=18)
                    self.assertEqual(p.returncode, 0, p.stderr)
                    self.assertEqual(list(Path(cwd).iterdir()), [launcher])
                new = log.read_text().splitlines()[len(old):]
                observations = defaultdict(list)
                for line in new:
                    m = re.search(r"^(\S+) .* q=(\S+) type=1 rcode=0 answers=1$", line)
                    self.assertIsNotNone(m, line)
                    stamp, name = m.groups()
                    observations[name].append(datetime.fromisoformat(stamp))
                self.assertEqual(Counter({n: len(v) for n, v in observations.items()}),
                                 Counter({n + ".training.test.": 8
                                          for n in ("portal", "archive", "control")}))
                groups[window] = {
                    name: [(b-a).total_seconds() for a, b in zip(values, values[1:])]
                    for name, values in observations.items()}
            # Tolerant wall-clock regression: not a learner scoring threshold.
            reference = groups["reference"]["control.training.test."]
            comparison = groups["comparison"]["control.training.test."]
            self.assertTrue(all(.5 < gap < 1.6 for gap in reference), reference)
            self.assertGreater(max(comparison), 3)
            self.assertTrue(any(gap < .6 for gap in comparison), comparison)


if __name__ == "__main__":
    unittest.main()
