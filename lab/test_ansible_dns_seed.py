"""Local idempotence test for the nadf_dns_seed Ansible role.

Runs against localhost in a temporary directory. Skipped when ansible-playbook
is not installed; it never contacts a VM or a range.
"""
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest

ROOT = Path(__file__).resolve().parent.parent
PLAYBOOK = ROOT / "lab" / "ansible" / "dns-seed.yml"


def run(dest, *extra):
    env = dict(os.environ, ANSIBLE_ROLES_PATH=str(ROOT / "lab" / "ansible" / "roles"),
               ANSIBLE_NOCOLOR="1", ANSIBLE_RETRY_FILES_ENABLED="0")
    return subprocess.run(
        ["ansible-playbook", "-i", "localhost,", "-c", "local", str(PLAYBOOK),
         "-e", "nadf_dns_seed_destination=" + str(dest), *extra],
        capture_output=True, text=True, env=env, timeout=300)


@unittest.skipUnless(shutil.which("ansible-playbook"), "ansible-playbook not installed")
class DnsSeedRoleTests(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        self.dest = self.tmp / "DNS-Lab"

    def tearDown(self):
        shutil.rmtree(self.tmp)

    def test_verify_only_fails_before_staging_and_writes_nothing(self):
        result = run(self.dest, "--tags", "verify")
        self.assertNotEqual(result.returncode, 0, result.stdout)
        self.assertFalse(self.dest.exists())

    def test_apply_twice_then_verify(self):
        first = run(self.dest)
        self.assertEqual(first.returncode, 0, first.stdout + first.stderr)
        self.assertIn("changed=2", first.stdout)
        second = run(self.dest)
        self.assertEqual(second.returncode, 0, second.stdout + second.stderr)
        self.assertIn("changed=0", second.stdout)
        verify = run(self.dest, "--tags", "verify")
        self.assertEqual(verify.returncode, 0, verify.stdout + verify.stderr)
        self.assertIn("changed=0", verify.stdout)

    def test_refuses_to_replace_a_different_file(self):
        self.dest.mkdir()
        (self.dest / "03-dns.pcap").write_bytes(b"learner work")
        result = run(self.dest)
        self.assertNotEqual(result.returncode, 0, result.stdout)
        self.assertEqual((self.dest / "03-dns.pcap").read_bytes(), b"learner work")


if __name__ == "__main__":
    unittest.main()
