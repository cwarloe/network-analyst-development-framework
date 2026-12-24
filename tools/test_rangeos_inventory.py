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

    def test_refuses_insecure_url(self):
        with self.assertRaises(mod.InventoryError):
            mod.make_fetch("http://example.invalid", "test")


if __name__ == "__main__":
    unittest.main()
