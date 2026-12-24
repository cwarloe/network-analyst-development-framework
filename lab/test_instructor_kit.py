"""Check exact inclusion, source byte fidelity and failure on tampered PCAPs."""
import importlib.util
from pathlib import Path
import tempfile
import unittest
import zipfile

spec = importlib.util.spec_from_file_location("kit", Path(__file__).with_name("build-instructor-kit.py"))
kit = importlib.util.module_from_spec(spec)
spec.loader.exec_module(kit)


class InstructorKitTest(unittest.TestCase):
    def test_archive(self):
        with tempfile.TemporaryDirectory() as tmp:
            first, second = Path(tmp) / "one.zip", Path(tmp) / "two.zip"
            kit.build(first, "a" * 40)
            kit.build(second, "a" * 40)
            self.assertEqual(first.read_bytes(), second.read_bytes())
            with zipfile.ZipFile(first) as z:
                self.assertIsNone(z.testzip())
                self.assertEqual(set(z.namelist()), set(kit.FILES) | {"README.md", "SHA256SUMS"})
                self.assertEqual(len(z.namelist()), len(set(z.namelist())))
                sums = dict(line.split("  ", 1)[::-1] for line in z.read("SHA256SUMS").decode().splitlines())
                self.assertEqual(set(sums), set(z.namelist()) - {"SHA256SUMS"})
                for name in sums:
                    self.assertEqual(kit.digest(z.read(name)), sums[name])
                    if name in kit.FILES:
                        self.assertEqual(z.read(name), (kit.ROOT / name).read_bytes())
                self.assertIn(b"Instructor only", z.read("README.md"))
                self.assertIn(b"a" * 40, z.read("README.md"))
            with self.assertRaises(FileExistsError):
                kit.build(first, "a" * 40)

    def test_modified_capture_refused(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            for name in kit.FILES:
                path = root / name
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_bytes((kit.ROOT / name).read_bytes())
            (root / "assets/pcaps/03-dns.pcap").write_bytes(b"not the committed capture")
            out = root / "kit.zip"
            with self.assertRaisesRegex(ValueError, "Capture digest mismatch"):
                kit.build(out, "a" * 40, root)
            self.assertFalse(out.exists())


if __name__ == "__main__":
    unittest.main()
