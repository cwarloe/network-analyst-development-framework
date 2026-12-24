"""Offline fixtures for rangeos-inventory.py; no API or real environment required."""
import importlib.util
from pathlib import Path
import unittest

spec = importlib.util.spec_from_file_location("inventory", Path(__file__).with_name("rangeos-inventory.py"))
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)


class InventoryTests(unittest.TestCase):
    def test_pages_and_sensitive_fields(self):
        records = [{"uuid": str(i), "name": "test", "script": "secret", "ansiblePassword": "secret"} for i in range(51)]
        def fetch(resource, offset, limit):
            return {"offset": offset, "totalCount": len(records), "data": records[offset:offset+limit]}
        output = mod.collect(fetch, "telemetry-agents")
        self.assertEqual(len(output), 51)
        self.assertEqual(set(output[0]), {"name", "uuid"})

    def test_malformed_nested_values_not_retained(self):
        row = {"uuid": "s1", "name": {"secret": "x"}, "packages": [{"secret": "x"}]}
        output = mod.collect(lambda *_: {"offset": 0, "totalCount": 1, "data": [row]}, "scenarios")
        self.assertEqual(output, [{"uuid": "s1", "name": ""}])

    def test_empty(self):
        self.assertEqual(mod.collect(lambda *_: {"offset": 0, "totalCount": 0, "data": []}, "scenarios"), [])

    def test_bad_response(self):
        with self.assertRaises(mod.InventoryError):
            mod.collect(lambda *_: {"offset": 0, "totalCount": 0}, "scenarios")

    def test_broken_pagination(self):
        with self.assertRaises(mod.InventoryError):
            mod.collect(lambda *_: {"offset": 0, "totalCount": 1, "data": []}, "scenarios")

    def test_linked_and_unresolved(self):
        data = {"scenarios": [{"uuid": "s1", "name": "one", "packages": ["p1"]},
                              {"uuid": "s2", "name": "two", "packages": ["missing"]}],
                "packages": [{"uuid": "p1", "telemetryAgents": ["a1"]}],
                "telemetry-agents": [{"uuid": "a1"}],
                "auto-graders": [{"uuid": "g1", "telemetryAgent": "a1"}]}
        rows = mod.correlate(data)
        self.assertEqual(rows[0]["grader_ids"], ["g1"])
        self.assertFalse(rows[0]["relationship_incomplete"])
        self.assertTrue(rows[1]["relationship_incomplete"])

    def test_provisioning_inventory(self):
        requested = []
        def fetch(resource, offset, limit):
            requested.append(resource)
            if resource == "ansible-roles":
                raise mod.InventoryError("ansible-roles: HTTP 403")
            return {"offset": 0, "totalCount": 1, "data": [{
                "uuid": "id", "name": "safe", "cloudInit": {"userData": "secret"},
                "publicUrl": "signed-url", "roleDetails": [{"roleVariables": {"password": "secret"}}]
            }]}
        result, status = mod.provisioning_inventory(fetch, True)
        self.assertEqual(requested, list(mod.PROVISIONING_RESOURCES))
        self.assertEqual(status, 2)
        self.assertNotIn("ansible-roles", result["visible_resource_counts"])
        self.assertIn("ansible-roles", result["unavailable_resources"])
        self.assertEqual(result["local_provisioning_details"]["vm-specifications"],
                         [{"uuid": "id", "name": "safe"}])
        self.assertNotIn("secret", str(result))
        self.assertNotIn("signed-url", str(result))

    def test_provisioning_paths(self):
        self.assertEqual(mod.RESOURCE_PATHS["vm-images"], "/v1/content/assets/virtual-machine/images")
        self.assertEqual(mod.RESOURCE_PATHS["ansible-playbooks"], "/v1/provisioning-service/ansible-playbook")
        self.assertEqual(mod.RESOURCE_PATHS["ansible-roles"], "/v1/provisioning-service/ansible-role")
        self.assertEqual(mod.RESOURCE_PATHS["vm-specifications"], "/v1/content/range/vm-specifications")

    def test_deployed_inventory_walk_and_redaction(self):
        pages = {
            "/v1/manage/infrastructure/ranges": [{"uuid": "r1", "name": "range", "cmi5Key": "secret"}],
            "/v1/manage/range/r1/scenarios": [{"uuid": "d1", "name": "deployed", "scenarioId": "s1",
                                                 "status": "Ready", "studentUsername": "learner-pii",
                                                 "deployedBy": "learner-pii"}],
            "/v1/manage/range/r1/scenarios/d1/range-vms": [
                {"uuid": "v1", "name": "vm", "status": "Running", "running": True,
                 "cloudInit": {"userData": "secret"}, "message": "secret"}],
            "/v1/manage/range/r1/scenarios/d1/ansible-playbook": [
                {"uuid": "p1", "name": "play", "ready": False, "roleDetails": [{"roleVariables": "secret"}]}],
            "/v1/manage/range/r1/scenarios/d1/virtual-machine-snapshots": [
                {"name": "snap", "vmName": "vm", "readyToUse": True}],
            "/v1/manage/range/r1/scenarios/d1/v1/virtual-machine-restores": [
                {"name": "restore", "snapshotName": "snap", "status": "Succeeded"}],
        }
        requested = []
        def fetch(resource, offset, limit, path=None):
            requested.append(path)
            if path.endswith("/range-vm-exports"):
                # No pagination fields: the spec lists no query parameters for exports.
                return {"data": [{"name": "exp", "status": "Done", "jwtToken": "secret",
                                  "uploadUrl": "https://signed.invalid/secret"}]}
            rows = pages[path]
            return {"offset": offset, "totalCount": len(rows), "data": rows[offset:offset + limit]}
        result, status = mod.deployed_inventory(fetch, local_details=True, with_restores=True)
        self.assertEqual(status, 0)
        self.assertEqual(result["visible_resource_counts"], {
            "deployed-scenarios": 1, "range-vms": 1, "deployed-playbooks": 1,
            "snapshots": 1, "exports": 1, "restores": 1})
        self.assertEqual(result["status_counts"]["deployed-playbooks by ready"], {"False": 1})
        self.assertNotIn("secret", str(result))
        self.assertNotIn("learner-pii", str(result))
        self.assertFalse(any("auto-graders" in p for p in requested))

    def test_deployed_partial_failure_is_not_zero(self):
        def fetch(resource, offset, limit, path=None):
            if path == "/v1/manage/infrastructure/ranges":
                return {"offset": 0, "totalCount": 1, "data": [{"uuid": "r/1"}]}
            if path == "/v1/manage/range/r%2F1/scenarios":
                return {"offset": 0, "totalCount": 1, "data": [{"uuid": "d1"}]}
            if path.endswith("/virtual-machine-snapshots"):
                raise mod.InventoryError("snapshots: HTTP 403; check permission and API version")
            return {"offset": 0, "totalCount": 0, "data": []}
        result, status = mod.deployed_inventory(fetch)
        self.assertEqual(status, 2)
        self.assertIn("snapshots", result["unavailable_resource_lists"])
        self.assertNotIn("local_deployed_details", result)
        self.assertNotIn("restores", result["visible_resource_counts"])

    def test_deployed_ranges_unavailable(self):
        def fetch(*_args, **_kw):
            raise mod.InventoryError("ranges: HTTP 401; check permission and API version")
        result, status = mod.deployed_inventory(fetch)
        self.assertEqual(status, 2)
        self.assertIn("ranges", result["unavailable_resources"])

    def test_refuses_insecure_url(self):
        with self.assertRaises(mod.InventoryError):
            mod.make_fetch("http://example.invalid", "test")


if __name__ == "__main__":
    unittest.main()
