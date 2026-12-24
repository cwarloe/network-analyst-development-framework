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
from urllib.parse import quote, urlencode, urlsplit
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

# Deployed (manage) resources for snapshot, restore and export planning.
# Explicit per-resource allowlists: deployed scenarios carry learner identity
# (studentUsername, studentId, deployedBy, classId) and exports carry a bearer
# token and an upload URL. None of those is ever retained.
DEPLOYED_FIELDS = {
    "ranges": ("uuid", ("name",)),
    "deployed-scenarios": ("uuid", ("name", "scenarioId", "status")),
    "range-vms": ("uuid", ("name", "status", "running", "kubevirtVmStatus",
                           "migrationSupported")),
    "deployed-playbooks": ("uuid", ("name", "vmSpecification", "ready", "status",
                                    "requiresElevatedPrivileges")),
    "snapshots": ("name", ("vmName", "phase", "readyToUse")),
    "exports": ("name", ("virtualMachineSnapshotName", "imageName", "status")),
    "restores": ("name", ("snapshotName", "vmName", "complete", "ready", "status")),
}
SCENARIO_CHILDREN = {
    "range-vms": "range-vms",
    "deployed-playbooks": "ansible-playbook",
    "snapshots": "virtual-machine-snapshots",
    "exports": "range-vm-exports",
}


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

    def fetch(resource, offset, limit, path=None):
        url = (base.rstrip("/") + (path or RESOURCE_PATHS[resource]) + "?"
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


def _safe_scalar(value):
    return value if isinstance(value, (str, bool, int)) and not isinstance(value, float) else None


def collect_deployed(fetch, resource, path, offset_optional=False):
    """Paginated GET of a deployed resource, keeping only allowlisted scalars."""
    key, scalars = DEPLOYED_FIELDS[resource]
    records, seen, offset, total = [], set(), 0, None
    for _ in range(1000):
        page = fetch(resource, offset, PAGE_SIZE, path=path)
        if not isinstance(page, dict) or not isinstance(page.get("data"), list):
            raise InventoryError(resource + ": unexpected response; not an empty inventory")
        data = page["data"]
        count = page.get("totalCount")
        if offset_optional and count is None and offset == 0:
            count = len(data)  # Spec lists no pagination parameters for this route.
        page_offset = page.get("offset", 0 if offset_optional and offset == 0 else None)
        if type(count) is not int or count < 0 or page_offset != offset:
            raise InventoryError(resource + ": invalid pagination metadata")
        if total is not None and count != total:
            raise InventoryError(resource + ": inventory changed; retry")
        total = count
        for row in data:
            if not isinstance(row, dict) or not isinstance(row.get(key), str) or not row[key]:
                raise InventoryError(resource + ": missing " + key)
            if row[key] in seen:
                raise InventoryError(resource + ": duplicate " + key + "; retry inventory")
            seen.add(row[key])
            safe = {key: row[key]}
            for field in scalars:
                value = _safe_scalar(row.get(field))
                if value is not None:
                    safe[field] = value
            records.append(safe)
        offset += len(data)
        if offset == total:
            return records
        if not data or offset > total:
            raise InventoryError(resource + ": incomplete or inconsistent pagination")
    raise InventoryError(resource + ": page limit exceeded")


def _seg(value):
    return quote(value, safe="")


def deployed_inventory(fetch, local_details=False, with_restores=False):
    """Read-only walk: ranges -> deployed scenarios -> VMs, playbooks, snapshots, exports."""
    counts = {r: 0 for r in DEPLOYED_FIELDS if r != "ranges"}
    status = {"range-vms": {}, "deployed-playbooks": {}, "snapshots": {}, "exports": {}, "restores": {}}
    errors, tree = {}, []

    def fail(resource, exc):
        # Messages name only the resource type and HTTP status, never an ID.
        errors.setdefault(resource, set()).add(str(exc))

    def tally(resource, rows, field):
        for row in rows:
            label = str(row.get(field, "unreported"))
            status[resource][label] = status[resource].get(label, 0) + 1

    try:
        ranges = collect_deployed(fetch, "ranges", "/v1/manage/infrastructure/ranges")
    except InventoryError as exc:
        return {"unavailable_resources": {"ranges": str(exc)}}, 2
    for rng in ranges:
        rbase = "/v1/manage/range/" + _seg(rng["uuid"])
        try:
            scenarios = collect_deployed(fetch, "deployed-scenarios", rbase + "/scenarios")
        except InventoryError as exc:
            fail("deployed-scenarios", exc)
            continue
        counts["deployed-scenarios"] += len(scenarios)
        rnode = dict(rng, scenarios=[])
        for scen in scenarios:
            # The spec does not say whether {scenarioId} here is the deployed
            # scenario's uuid or its source scenarioId; uuid is assumed. Verify locally.
            sbase = rbase + "/scenarios/" + _seg(scen["uuid"])
            snode = dict(scen)
            for resource, leaf in SCENARIO_CHILDREN.items():
                try:
                    rows = collect_deployed(fetch, resource, sbase + "/" + leaf,
                                            offset_optional=(resource == "exports"))
                except InventoryError as exc:
                    fail(resource, exc)
                    continue
                counts[resource] += len(rows)
                snode[resource] = rows
            tally("range-vms", snode.get("range-vms", []), "status")
            tally("deployed-playbooks", snode.get("deployed-playbooks", []), "ready")
            tally("snapshots", snode.get("snapshots", []), "readyToUse")
            tally("exports", snode.get("exports", []), "status")
            if with_restores:
                for vm in snode.get("range-vms", []):
                    try:
                        rows = collect_deployed(fetch, "restores", sbase + "/" + _seg(vm["uuid"])
                                                + "/virtual-machine-restores")
                    except InventoryError as exc:
                        fail("restores", exc)
                        continue
                    counts["restores"] += len(rows)
                    tally("restores", rows, "status")
                    vm["restores"] = rows
            rnode["scenarios"].append(snode)
        tree.append(rnode)
    if not with_restores:
        del counts["restores"], status["restores"]
    result = {
        "visible_ranges": len(ranges),
        "visible_resource_counts": counts,
        "status_counts": {"range-vms by status": status["range-vms"],
                          "deployed-playbooks by ready": status["deployed-playbooks"],
                          "snapshots by readyToUse": status["snapshots"],
                          "exports by status": status["exports"],
                          **({"restores by status": status["restores"]} if with_restores else {})},
        "unavailable_resource_lists": {k: sorted(v) for k, v in errors.items()},
        "note": "Visible deployed resources only; a ready flag is the platform's report, not a learner readiness check.",
    }
    if local_details:
        result["local_deployed_details"] = tree
    return result, 2 if errors else 0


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
    parser.add_argument("--deployed", action="store_true",
                        help="List visible ranges, deployed scenarios, range VMs, applied playbooks, "
                             "snapshots and exports (read-only; no grading resources)")
    parser.add_argument("--restores", action="store_true",
                        help="With --deployed, also list restore records for each visible VM")
    parser.add_argument("--local-details", action="store_true",
                        help="Show resource names, IDs and selected relationship IDs; keep output inside the authorized boundary")
    args = parser.parse_args()
    try:
        fetch = make_fetch(os.environ.get("RANGEOS_API_BASE", ""),
                           os.environ.get("RANGEOS_ACCESS_TOKEN", ""))
        if args.deployed:
            result, status = deployed_inventory(fetch, args.local_details, args.restores)
            print(json.dumps(result, indent=2))
            return status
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
