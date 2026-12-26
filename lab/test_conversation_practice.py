"""Instructor-side regression: use native curl against separate loopback cases."""
import shutil
import socket
import subprocess
import unittest
from test_dns_live_labs import HOST, command, free_port, service


@unittest.skipUnless(shutil.which("curl"), "native curl unavailable")
class ConversationPractice(unittest.TestCase):
    def test_cases(self):
        expected = {
            "a": ("inventory.training.test", "/stock/current", "503", "Stock list temporarily unavailable.\n"),
            "b": ("dispatch.training.test", "/dispatch/jobs/42", "200", '{"job":42,"state":"awaiting_pickup"}\n'),
        }
        for case, (host, path, code, body) in expected.items():
            with self.subTest(case=case):
                port = free_port(socket.SOCK_STREAM)
                with service("conversation-practice.py", "Conversation fixture ready",
                             "--case", case, "--port", port):
                    result = subprocess.run(command("conversation-practice.py", "emit", "--case", case,
                                                    "--port", port), check=True, capture_output=True,
                                            text=True, timeout=15)
                    self.assertIn("Conversation workload complete", result.stdout)
                    actual = subprocess.run(["curl", "-q", "--noproxy", "*", "--max-time", "3",
                                             "-sS", "-H", f"Host: {host}", "-w", "\n%{http_code}",
                                             f"http://{HOST}:{port}{path}"],
                                            check=True, capture_output=True, text=True, timeout=5)
                    self.assertEqual(actual.stdout, body + "\n" + code)
