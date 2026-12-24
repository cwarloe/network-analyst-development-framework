"""Real UDP DNS and native curl, independent of fixture implementation."""
from pathlib import Path
import os
import shutil
import socket
import subprocess
import tempfile
import unittest

from test_dns_live_labs import HOST, command, free_port, request, service

CASES = (
    ("dispatch", 0, 0, "200"),
    ("inventory", 3, 0, "200"),
    ("schedule", 0, 7, "000"),
    ("billing", 0, 60, "000"),
    ("metrics", 0, 0, "503"),
)


def ports():
    values = set()
    while len(values) < 3:
        values.add(free_port(socket.SOCK_STREAM))
    return tuple(sorted(values))


def curl_args(cert, name, port):
    return ["curl", "-q", "--noproxy", "*", "--max-time", "4",
            "--cacert", str(cert), "--resolve", f"{name}:{port}:{HOST}",
            "-sS", "-o", "-", "-w", "\n%{http_code}", f"https://{name}:{port}/health"]


def native_curl(cert, name, port):
    env = dict(os.environ)
    env.pop("SSLKEYLOGFILE", None)
    return subprocess.run(curl_args(cert, name, port), capture_output=True, text=True,
                          timeout=6, env=env)


@unittest.skipUnless(shutil.which("curl") and shutil.which("openssl"), "native tools missing")
class LayeredLab(unittest.TestCase):
    def test_five_cases_and_exclusive_binding(self):
        udp, tcp, closed = ports()
        with tempfile.TemporaryDirectory() as d:
            cert = Path(d) / "public.pem"
            args = ("--cert", cert, "--dns-port", udp, "--tls-port", tcp, "--closed-port", closed)
            with service("layered-service-lab.py", "Layered fixture ready", *args):
                original = cert.read_bytes()
                self.assertNotIn(b"PRIVATE KEY", original)
                self.assertEqual(list(Path(d).iterdir()), [cert])
                for short, rcode, exitcode, status in CASES:
                    name = short + ".training.test"
                    with self.subTest(name=name):
                        result = request(udp, name)
                        self.assertEqual(result[:3], (3, 0, 1) if rcode else (0, 1, 0))
                        if not rcode:
                            self.assertEqual(result[3][-4:], socket.inet_aton(HOST))
                        p = native_curl(cert, name, closed if short == "schedule" else tcp)
                        self.assertEqual(p.returncode, exitcode, p.stderr)
                        self.assertEqual(p.stdout.splitlines()[-1], status)
                self.assertEqual(request(udp, "outside.test.")[:3], (5, 0, 0))
                verify = subprocess.run(command("layered-service-lab.py", "verify", *args),
                                        capture_output=True, text=True, timeout=15)
                self.assertEqual(verify.returncode, 0, verify.stderr)
                duplicate = subprocess.run(command("layered-service-lab.py", "serve", *args),
                                           capture_output=True, timeout=5)
                self.assertNotEqual(duplicate.returncode, 0)
                self.assertEqual(cert.read_bytes(), original)
                with socket.socket() as sock:
                    with self.assertRaises(OSError):
                        sock.bind((HOST, closed))
            self.assertIsNone(request(udp, "dispatch.training.test", timeout=.15))
            with socket.socket() as sock:
                sock.bind((HOST, closed))


if __name__ == "__main__":
    unittest.main()
