"""Native curl regression, not an assessment of a learner."""
import shutil
import socket
import subprocess
import unittest
from test_dns_live_labs import HOST, free_port, service

CASES = {
    ("a", "before"): (0, 403),
    ("a", "after"): (200, 403),
    ("b", "before"): (503, 403),
    ("b", "after"): (503, 200),
}


def ports():
    a = free_port(socket.SOCK_STREAM)
    b = free_port(socket.SOCK_STREAM)
    while b == a:
        b = free_port(socket.SOCK_STREAM)
    return a, b


def request(port, path):
    result = subprocess.run(
        ["curl", "-q", "--noproxy", "*", "--max-time", "3", "--http1.1",
         "--silent", "--show-error", "--output", "-", "--write-out", "\\n%{http_code}",
         f"http://{HOST}:{port}/{path}"], capture_output=True, text=True, timeout=5)
    status = int(result.stdout.splitlines()[-1])
    assert result.returncode == (7 if status == 0 else 0), result
    return status


@unittest.skipUnless(shutil.which("curl"), "native curl unavailable")
class HandoffLab(unittest.TestCase):
    def test_cases(self):
        assigned = {case: ports() for case in ("a", "b")}
        for (case, phase), expected in CASES.items():
            with self.subTest(case=case, phase=phase):
                a, b = assigned[case]
                with service("handoff-lab.py", "Handoff fixture ready", "--case", case,
                             "--phase", phase, "--primary-port", a, "--secondary-port", b):
                    actual = request(a, "work"), request(b, "work")
                    self.assertEqual(actual, expected)
                    self.assertEqual(request(b, "control"), 200)
                    print(f"{case}/{phase}: primary={actual[0]}, secondary={actual[1]}, control=200")

    def test_no_invalid_ports(self):
        from test_dns_live_labs import command
        for a, b in ((18086, 18086), (80, 18087)):
            result = subprocess.run(command("handoff-lab.py", "serve", "--case", "a",
                                    "--phase", "before", "--primary-port", a,
                                    "--secondary-port", b), capture_output=True, timeout=3)
            self.assertNotEqual(result.returncode, 0)


if __name__ == "__main__":
    unittest.main()
