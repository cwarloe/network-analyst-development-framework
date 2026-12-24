"""Offline tests for rangeos-provision.py; a fake sender stands in for the API."""
import importlib.util
import io
import json
from pathlib import Path
import sys
import tempfile
import unittest
from contextlib import redirect_stdout

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("prov", HERE / "rangeos-provision.py")
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)
bspec = importlib.util.spec_from_file_location("build", HERE.parent / "lab" / "rangeos" / "build.py")
build = importlib.util.module_from_spec(bspec)
bspec.loader.exec_module(build)


class Fake:
    def __init__(self, responses=None):
        self.calls, self.responses = [], responses or {}

    def __call__(self, method, route, body, content_type):
        self.calls.append((method, route, body, content_type))
        return self.responses.get((method, route), {"uuid": "new-id", "jwtToken": "secret",
                                                    "uploadUrl": "https://signed.invalid/x"})


def run(argv, client):
    out = io.StringIO()
    with redirect_stdout(out):
        status = mod.main(argv, client)
    return status, out.getvalue()


class ProvisionTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        build.build(Path(self.tmp.name), ["dns-failure-lab"])
        self.lab = Path(self.tmp.name) / "dns-failure-lab"

    def tearDown(self):
        self.tmp.cleanup()

    def test_dry_run_sends_nothing(self):
        fake = Fake()
        client = mod.Client("", "", apply=False, send=fake)
        status, out = run(["install-lab", "--lab-dir", str(self.lab), "--vm-spec", "s1", "--cpe", "c1"], client)
        self.assertEqual(status, 0)
        self.assertEqual(fake.calls, [])
        self.assertIn("Dry run only", out)

    def test_apply_refuses_unfilled_placeholders(self):
        fake = Fake()
        client = mod.Client("", "", apply=True, send=fake)
        status, _ = run(["install-lab", "--lab-dir", str(self.lab), "--vm-spec", "s1", "--cpe", "c1"], client)
        self.assertEqual(status, 2)
        self.assertEqual(len(fake.calls), 1)  # only the role upload went

    def test_install_lab_fills_ids_and_hides_secrets(self):
        fake = Fake()
        client = mod.Client("", "", apply=True, send=fake)
        status, out = run(["install-lab", "--lab-dir", str(self.lab), "--vm-spec", "spec-9", "--cpe", "cpe-1",
                           "--set", "REPLACE_WITH_LEARNER_ACCOUNT=learner"], client)
        self.assertEqual(status, 0)
        (m1, r1, body1, ct1), (m2, r2, body2, ct2) = fake.calls
        self.assertEqual((m1, r1), ("POST", "/v1/provisioning-service/ansible-role"))
        self.assertTrue(ct1.startswith("multipart/form-data; boundary="))
        self.assertIn(b'name="systemCpeUuids"\r\n\r\ncpe-1', body1)
        self.assertIn(b'filename="nadf_dns_failure_lab.tar.gz"', body1)
        playbook = json.loads(body2)
        self.assertEqual(playbook["vmSpecification"], "spec-9")
        self.assertEqual(playbook["roleDetails"][0]["ansibleRole"], "new-id")
        self.assertEqual(playbook["roleDetails"][0]["roleVariables"]["nadf_dns_failure_lab_learner_user"], "learner")
        self.assertNotIn("secret", out)
        self.assertNotIn("signed.invalid", out)

    def test_add_to_package_keeps_other_fields(self):
        route = "/v1/content/range/packages/p1"
        current = {"uuid": "p1", "dateCreated": "x", "name": "test copy", "ansiblePlaybooks": ["old"],
                   "vmSpecifications": ["v0"], "rangeNetworks": ["n1"]}
        fake = Fake({("GET", route): current, ("PUT", route): {"uuid": "p1"}})
        client = mod.Client("", "", apply=True, send=fake)
        status, _ = run(["add-to-package", "--package", "p1", "--playbook", "pb1", "--vm-spec", "v1"], client)
        self.assertEqual(status, 0)
        sent = json.loads(fake.calls[1][2])
        self.assertEqual(sent["ansiblePlaybooks"], ["old", "pb1"])
        self.assertEqual(sent["vmSpecifications"], ["v0", "v1"])
        self.assertEqual(sent["rangeNetworks"], ["n1"])
        self.assertNotIn("uuid", sent)
        self.assertNotIn("dateCreated", sent)

    def test_snapshot_restore_export_routes(self):
        fake = Fake()
        client = mod.Client("", "", apply=True, send=fake)
        base = ["--range", "r1", "--scenario", "s1"]
        run(["snapshot", *base, "--vm", "v1"], client)
        run(["restore", *base, "--vm", "v1", "--snapshot", "snap"], client)
        run(["export", *base, "--snapshot", "snap", "--image", "nadf-img"], client)
        run(["vm", *base, "--vm", "v1", "stop"], client)
        routes = [c[1] for c in fake.calls]
        self.assertEqual(routes, [
            "/v1/manage/range/r1/scenarios/s1/virtual-machine-snapshots/v1",
            "/v1/manage/range/r1/scenarios/s1/v1/virtual-machine-restores/snap",
            "/v1/manage/range/r1/scenarios/s1/range-vm-exports",
            "/v1/manage/range/r1/scenarios/s1/range-vms/v1/stop"])
        self.assertEqual(json.loads(fake.calls[2][2]),
                         {"virtualMachineSnapshotName": "snap", "imageName": "nadf-img"})

    def test_rejects_bad_ids_and_qcow2_names(self):
        client = mod.Client("", "", apply=True, send=Fake())
        status, _ = run(["snapshot", "--range", "../x", "--scenario", "s1", "--vm", "v1"], client)
        self.assertEqual(status, 2)
        status, _ = run(["export", "--range", "r", "--scenario", "s", "--snapshot", "a", "--image", "x.qcow2"], client)
        self.assertEqual(status, 2)

    def test_apply_needs_https_and_token(self):
        with self.assertRaises(mod.ProvisionError):
            mod.Client("http://example.invalid", "t", apply=True)
        with self.assertRaises(mod.ProvisionError):
            mod.Client("https://example.invalid", "", apply=True)


if __name__ == "__main__":
    unittest.main()
