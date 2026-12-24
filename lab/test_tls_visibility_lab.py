"""Real HTTPS, native curl and OpenSSL tests; no external network or trust change."""
from pathlib import Path
import shutil
import socket
import ssl
import subprocess
import tempfile
import unittest

from test_dns_live_labs import HOST, command, free_port, service

NAME = "files.training.test"


def curl_args(port, name, cert=None):
    args = ["curl", "-q", "--noproxy", "*", "--max-time", "4",
            "--resolve", f"{name}:{port}:{HOST}"]
    if cert is not None:
        args += ["--cacert", str(cert)]
    return args + ["-sS", "-i", f"https://{name}:{port}/health"]


@unittest.skipUnless(shutil.which("curl") and shutil.which("openssl") and ssl.HAS_TLSv1_3,
                     "requires curl, openssl and TLS 1.3")
class TLSVisibility(unittest.TestCase):
    def test_actual_tls_versions_and_verified_https(self):
        a, b = free_port(socket.SOCK_STREAM), free_port(socket.SOCK_STREAM)
        with tempfile.TemporaryDirectory() as d:
            cert = Path(d) / "public.pem"
            args = ("--cert", cert, "--tls12-port", a, "--tls13-port", b)
            with service("tls-visibility-lab.py", "TLS fixture ready", *args):
                self.assertEqual(list(Path(d).iterdir()), [cert])
                self.assertNotIn("PRIVATE KEY", cert.read_text())
                ready = subprocess.run(command("tls-visibility-lab.py", "verify", *args),
                                       capture_output=True, text=True, timeout=10)
                self.assertEqual(ready.returncode, 0, ready.stderr)
                for port, version in ((a, "TLSv1.2"), (b, "TLSv1.3")):
                    client = subprocess.run(curl_args(port, NAME, cert),
                                            capture_output=True, text=True, timeout=6)
                    self.assertEqual(client.returncode, 0, client.stderr)
                    self.assertIn("HTTP/1.1 200 OK", client.stdout)
                    self.assertIn('"state":"ready"', client.stdout)
                    check = subprocess.run(["openssl", "s_client", "-connect", f"{HOST}:{port}",
                                            "-servername", NAME, "-verify_hostname", NAME,
                                            "-CAfile", str(cert), "-verify_return_error", "-brief"],
                                           input="", capture_output=True, text=True, timeout=6)
                    self.assertEqual(check.returncode, 0, check.stderr)
                    self.assertIn("Protocol version: " + version, check.stderr + check.stdout)
                    self.assertIn("Verification: OK", check.stderr + check.stdout)
                    wrong = subprocess.run(curl_args(port, "wrong.training.test", cert),
                                           capture_output=True, timeout=6)
                    self.assertEqual(wrong.returncode, 60)
                    untrusted = subprocess.run(curl_args(port, NAME),
                                               capture_output=True, timeout=6)
                    self.assertEqual(untrusted.returncode, 60)
                # A duplicate startup must not overwrite public certificate or bind ports.
                old = cert.read_bytes()
                dup = subprocess.run(command("tls-visibility-lab.py", "serve", *args),
                                     capture_output=True, timeout=5)
                self.assertNotEqual(dup.returncode, 0)
                self.assertEqual(cert.read_bytes(), old)
            # A new session with a new output path produces fresh trust material.
            new = Path(d) / "second.pem"
            with service("tls-visibility-lab.py", "TLS fixture ready", "--cert", new,
                         "--tls12-port", a, "--tls13-port", b):
                self.assertNotEqual(new.read_bytes(), old)
                stale = subprocess.run(curl_args(a, NAME, cert), capture_output=True, timeout=6)
                self.assertEqual(stale.returncode, 60)


if __name__ == "__main__":
    unittest.main()
