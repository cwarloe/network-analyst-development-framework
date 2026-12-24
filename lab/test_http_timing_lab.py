"""True curl measurements of real HTTP messages on the instructor fixture."""
import shutil
import socket
import subprocess
import unittest

from test_dns_live_labs import HOST, command, free_port, service


def native_request(port, path):
    r = subprocess.run(
        ["curl", "--disable", "--noproxy", "*", "--http1.1", "--max-time", "8", "-sS",
         "-w", "\n%{http_code} %{time_connect} %{time_starttransfer} %{time_total}",
         f"http://{HOST}:{port}{path}"], capture_output=True, text=True, timeout=10)
    if r.returncode:
        raise AssertionError(r.stderr)
    payload, metrics = r.stdout.rsplit("\n", 1)
    status, connect, start, total = metrics.split()
    assert status == "200" and payload == "part-one\npart-two\n", r.stdout
    return tuple(map(float, (connect, start, total)))


# Expectations independent of fixture code. Tolerances are test-runner guards,
# not scoring criteria or universal network latency thresholds.
EXPECTED = (("/status", False, False), ("/inventory", True, False),
            ("/receipt", False, True), ("/archive", True, True))


def assert_timings(values, before, body):
    connect, start, total = values
    assert 0 <= connect < .7, values
    for gap, delayed in ((start-connect, before), (total-start, body)):
        assert (.9 <= gap < 2.2 if delayed else 0 <= gap < .7), values


@unittest.skipUnless(shutil.which("curl"), "native curl unavailable")
class TimingLab(unittest.TestCase):
    def test_real_http_phase_timing_and_exclusive_bind(self):
        port = free_port(socket.SOCK_STREAM)
        with service("http-timing-lab.py", "HTTP timing fixture ready", "--port", port):
            duplicate = subprocess.run(command("http-timing-lab.py", "serve", "--port", port),
                                       capture_output=True, timeout=3)
            self.assertNotEqual(duplicate.returncode, 0)
            for path, before, body in EXPECTED:
                measured = native_request(port, path)
                assert_timings(measured, before, body)
                print(f"{path}: connect/first/total = {measured}")
            missing = subprocess.run(["curl", "--disable", "--noproxy", "*", "-sS", "-o", "/dev/null",
                                      "-w", "%{http_code}", "--max-time", "3",
                                      f"http://{HOST}:{port}/not-assigned"],
                                     capture_output=True, text=True, timeout=4)
            self.assertEqual(missing.stdout, "404")
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
            s.settimeout(.5)
            self.assertNotEqual(s.connect_ex((HOST, port)), 0)


if __name__ == "__main__":
    unittest.main()
