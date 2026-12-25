"""Run the actual isolated curl workload against the instructor fixture."""
import shutil
import socket
import subprocess
import unittest
from test_dns_live_labs import HOST, command, free_port, service


@unittest.skipUnless(shutil.which("curl"), "native curl unavailable")
class ExplanationLab(unittest.TestCase):
    def test_native_cases(self):
        for case in ("a", "b"):
            with self.subTest(case=case):
                port = free_port(socket.SOCK_STREAM)
                with service("explanation-lab.py", "Explanation fixture ready", "--case", case,
                             "--port", port):
                    result = subprocess.run(command("explanation-lab.py", "emit", "--case", case,
                                                    "--port", port), capture_output=True,
                                            text=True, timeout=15)
                    self.assertEqual(result.returncode, 0, result.stderr)
                    self.assertIn("Training workload complete", result.stdout)
                    # Independent direct probe: the service is bound to the
                    # assigned loopback port, not a DNS-derived destination.
                    result = subprocess.run(["curl", "-q", "--noproxy", "*", "--max-time", "3",
                                             "-sS", "-o", "-", "-w", "\\n%{http_code}",
                                             f"http://{HOST}:{port}/unknown"],
                                            capture_output=True, text=True, timeout=5)
                    self.assertEqual(result.returncode, 0, result.stderr)
                    self.assertEqual(result.stdout.splitlines()[-1], "404")


if __name__ == "__main__":
    unittest.main()
