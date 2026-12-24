#!/usr/bin/env python3
"""Read-only RangeOS inventory, based on the v0.28.0 public OpenAPI contract.

Run only inside an approved lab environment. No API writes; no raw responses,
scripts, passwords, tokens, or metadata are printed or persisted.
"""
import argparse
import json
import os
import ssl
import sys
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode, urlsplit
from urllib.request import HTTPRedirectHandler, HTTPSHandler, Request, build_opener

RESOURCES = ("scenarios", "packages", "telemetry-agents", "auto-graders")
PROVISIONING_RESOURCES = ("scenarios", "packages", "vm-specifications",
                          "vm-images", "ansible-playbooks", "ansible-roles")
RESOURCE_PATHS = {r: "/v1/content/range/" + r for r in
                  (*RESOURCES, "vm-specifications")}
RESOURCE_PATHS.update({
    "vm-images": "/v1/content/assets/virtual-machine/images",
    "ansible-playbooks": "/v1/provisioning-service/ansible-playbook",
    "ansible-roles": "/v1/provisioning-service/ansible-role",
})
PAGE_SIZE = 50


class InventoryError(Exception):
    pass


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        raise InventoryError("Unexpected redirect; verify the approved API base URL")


def make_fetch(base, token):
    try:
        parts = urlsplit(base)
        _ = parts.port
    except ValueError:
        raise InventoryError("Invalid RANGEOS_API_BASE") from None
    if (parts.scheme != "https" or not parts.hostname or parts.username
            or parts.password or parts.query or parts.fragment):
        raise InventoryError("RANGEOS_API_BASE must be an approved HTTPS base URL")
    if not token or any(c.isspace() for c in token):
        raise InventoryError("Supply an approved bearer token via RANGEOS_ACCESS_TOKEN")
    opener = build_opener(NoRedirect(), HTTPSHandler(context=ssl.create_default_context()))

    def fetch(resource, offset, limit):
        url = (base.rstrip("/") + RESOURCE_PATHS[resource] + "?"
               + urlencode({"offset": offset, "limit": limit}))
        req = Request(url, method="GET", headers={
            "Authorization": "Bearer " + token,
            "Accept": "application/json",
        })
        try:
            with opener.open(req, timeout=30) as response:
                body = response.read(32 * 1024 * 1024 + 1)
                if len(body) > 32 * 1024 * 1024:
                    raise InventoryError(resource + ": response too large")
                return json.loads(body)
        except HTTPError as exc:
            raise InventoryError(f"{resource}: HTTP {exc.code}; check permission and API version") from None
        except (URLError, TimeoutError, ValueError):
            raise InventoryError(resource + ": request or JSON decoding failed") from None

    return fetch


def collect(fetch, resource):
    records, seen, offset, total = [], set(), 0, None
    for _ in range(1000):
        page = fetch(resource, offset, PAGE_SIZE)
        if not isinstance(page, dict) or not isinstance(page.get("data"), list):
            raise InventoryError(resource + ": unexpected response; not an empty inventory")
        count = page.get("totalCount")
        if type(count) is not int or count < 0 or page.get("offset") != offset:
            raise InventoryError(resource + ": invalid pagination metadata")
        if total is not None and count != total:
            raise InventoryError(resource + ": inventory changed; retry")
        total = count
        data = page["data"]
        for row in data:
            if not isinstance(row, dict) or not isinstance(row.get("uuid"), str) or not row["uuid"]:
                raise InventoryError(resource + ": missing UUID")
            if row["uuid"] in seen:
                raise InventoryError(resource + ": duplicate UUID; retry inventory")
            seen.add(row["uuid"])
            # Explicit allowlist. Never retain scripts, metadata, or credentials.
            name = row.get("name", "")
            safe = {"uuid": row["uuid"], "name": name if isinstance(name, str) else ""}
            for field in ("packages", "telemetryAgents", "vmSpecifications", "ansiblePlaybooks"):
                value = row.get(field)
                if isinstance(value, list) and all(isinstance(x, str) for x in value):
                    safe[field] = value
            if isinstance(row.get("telemetryAgent"), str):
                safe["telemetryAgent"] = row["telemetryAgent"]
            if isinstance(row.get("vmSpecification"), str):
                safe["vmSpecification"] = row["vmSpecification"]
            records.append(safe)
        offset += len(data)
        if offset == total:
            return records
        if not data or offset > total:
            raise InventoryError(resource + ": incomplete or inconsistent pagination")
    raise InventoryError(resource + ": page limit exceeded")


def correlate(inventory):
    packages = {x["uuid"]: x for x in inventory["packages"]}
    agents = {x["uuid"] for x in inventory["telemetry-agents"]}
    graders = inventory["auto-graders"]
    results = []
    for scenario in inventory["scenarios"]:
        unknown = False
        package_ids = scenario.get("packages")
        if not isinstance(package_ids, list) or not all(isinstance(x, str) for x in package_ids):
            package_ids, unknown = [], True
        agent_ids = set()
        for package_id in package_ids:
            package = packages.get(package_id, {})
            ids = package.get("telemetryAgents")
            if not isinstance(ids, list) or not all(isinstance(x, str) for x in ids):
                unknown = True
                continue
            agent_ids.update(ids)
        if agent_ids - agents:
            unknown = True
        linked = [x for x in graders if isinstance(x.get("telemetryAgent"), str)
                  and x["telemetryAgent"] in agent_ids]
        if agent_ids and any(not isinstance(x.get("telemetryAgent"), str) for x in graders):
            unknown = True
        results.append({
            "scenario": scenario["uuid"], "name": scenario["name"],
            "linked_visible_graders": len(linked),
            "grader_ids": [x["uuid"] for x in linked],
            "relationship_incomplete": unknown,
        })
    return results


def provisioning_inventory(fetch, local_details=False):
    counts, errors, details = {}, {}, {}
    for resource in PROVISIONING_RESOURCES:
        try:
            rows = collect(fetch, resource)
        except InventoryError as exc:
            errors[resource] = str(exc)
            continue
        counts[resource] = len(rows)
        if local_details:
            details[resource] = rows
    result = {"visible_resource_counts": counts, "unavailable_resources": errors,
              "note": "Visible resources only; a listed resource does not prove guest or deployment readiness."}
    if local_details:
        result["local_provisioning_details"] = details
    return result, 2 if errors else 0


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--provisioning", action="store_true",
                        help="List VMs, images and Ansible resources without requesting grading resources")
    parser.add_argument("--local-details", action="store_true",
                        help="Show resource names, IDs and selected relationship IDs; keep output inside the authorized boundary")
    args = parser.parse_args()
    try:
        fetch = make_fetch(os.environ.get("RANGEOS_API_BASE", ""),
                           os.environ.get("RANGEOS_ACCESS_TOKEN", ""))
        if args.provisioning:
            result, status = provisioning_inventory(fetch, args.local_details)
            print(json.dumps(result, indent=2))
            return status
        inventory = {r: collect(fetch, r) for r in RESOURCES}
        rows = correlate(inventory)
        result = {
            "visible_resource_counts": {r: len(v) for r, v in inventory.items()},
            "scenarios_with_visible_linked_graders": sum(r["linked_visible_graders"] > 0 for r in rows),
            "scenarios_with_incomplete_relationships": sum(r["relationship_incomplete"] for r in rows),
            "note": "Only resources visible to this identity; inferred links are not proof of deployed autograders.",
        }
        if args.local_details:
            result["local_scenario_details"] = rows
        print(json.dumps(result, indent=2))
    except InventoryError as exc:
        print(f"Inventory stopped: {exc}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
