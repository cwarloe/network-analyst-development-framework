"""Offline checks for lab/rangeos/build-dns-seed.py (no API, no VM)."""
import base64
import hashlib
import importlib.util
import json
from pathlib import Path
import tarfile
import tempfile
import unittest

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("build", HERE / "rangeos" / "build-dns-seed.py")
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)


class BuildTests(unittest.TestCase):
    def test_outputs(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp)
            names = mod.build(out)
            self.assertEqual(names, ["ansible-playbook-create.json", "dns-seed-cloud-init.yaml",
                                     "nadf_dns_seed.tar.gz", "role-variables-schema.json"])
            with tarfile.open(out / "nadf_dns_seed.tar.gz") as tar:
                members = tar.getnames()
                pcap = tar.extractfile("nadf_dns_seed/files/03-dns.pcap").read()
            self.assertIn("nadf_dns_seed/tasks/main.yml", members)
            self.assertTrue(all(m.startswith("nadf_dns_seed/") for m in members))
            self.assertEqual(hashlib.sha256(pcap).hexdigest(), mod.SHA256)
            body = json.loads((out / "ansible-playbook-create.json").read_text())
            self.assertEqual(set(body) >= {"name", "parentPlaybooks", "roleDetails"}, True)
            cloud = (out / "dns-seed-cloud-init.yaml").read_text()
            self.assertTrue(cloud.startswith("#cloud-config\n"))
            b64 = next(l.split("content: ", 1)[1] for l in cloud.splitlines()
                       if l.strip().startswith("content: ") and "|" not in l)
            self.assertEqual(hashlib.sha256(base64.b64decode(b64)).hexdigest(), mod.SHA256)

    def test_reproducible(self):
        with tempfile.TemporaryDirectory() as a, tempfile.TemporaryDirectory() as b:
            mod.build(Path(a)); mod.build(Path(b))
            for name in ("nadf_dns_seed.tar.gz", "dns-seed-cloud-init.yaml"):
                self.assertEqual((Path(a) / name).read_bytes(), (Path(b) / name).read_bytes())


if __name__ == "__main__":
    unittest.main()
