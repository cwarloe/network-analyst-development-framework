# Import the NADF DNS seed into a RangeOS range

What this does: puts the pinned DNS capture `03-dns.pcap` (from lesson 03) on a Linux learner VM so Wireshark can open it, then lets you snapshot that clean state and turn it into a reusable image.

**Status of these steps.** Routes, field names and required fields come from By Light's published v0.28.0 API specification. None of this has been run against a real range yet. Check your installed version first (step 0). Do everything on a copy you can throw away, never on a shared scenario or VM specification.

## Files

Build them from the repository root with `python3 lab/rangeos/build-dns-seed.py --out build/rangeos`.

| File | What it is |
|---|---|
| `dns-seed-cloud-init.yaml` | Path A. cloud-init text for a VM specification's `cloudInit.userData` field. On first boot it writes the capture to `/srv/nadf/DNS-Lab/03-dns.pcap`, readable by everyone, and logs a digest check to `/var/log/nadf-dns-seed.log`. |
| `nadf_dns_seed.tar.gz` | Path B. The Ansible role, with the capture inside `files/`. |
| `role-variables-schema.json` | Path B. The variable schema RangeOS asks for when you upload a role. |
| `ansible-playbook-create.json` | Path B. The body for creating the playbook. It has two placeholders to replace. |

## Terms

- **VM specification**: RangeOS's definition of a VM (image, CPU, memory, disks, networks, cloud-init). A scenario's package lists the specifications it deploys.
- **cloud-init / NoCloud userData**: a text block the guest reads at first boot. RangeOS passes it inline. It only works if the guest image has cloud-init installed.
- **Ansible role**: a folder of tasks. RangeOS stores it as an uploaded archive. A **playbook** resource ties one or more roles, with their variables, to one VM specification.
- **CPE**: Common Platform Enumeration, a standard name for an OS such as Ubuntu 22.04. RangeOS requires at least one CPE ID (`systemCpeUuids`) on a role to say which systems it supports. Pick your Linux image's entry from your range's CPE list.
- **UUID**: the ID RangeOS gives every resource. The placeholders in the JSON file need two of them.

## Step 0. Check the API

In a shell inside your approved environment, set `RANGEOS_API_BASE` (your API's https base URL) and `RANGEOS_ACCESS_TOKEN` (a token from your normal sign-in). Never paste the token into a file. Then run the read-only inventory:

```bash
python3 tools/rangeos-inventory.py --provisioning
python3 tools/rangeos-inventory.py --deployed
```

The first lists VM specifications, images, playbooks and roles. The second lists what is deployed, with VM status and any snapshots. A `HTTP 403` line means your account lacks that permission. It is not an empty list.

## Path A. cloud-init (fewest moving parts)

1. Copy a Linux learner VM specification that already has Wireshark, or make a new one in the GUI, and give it a test name.
2. Paste the whole of `dns-seed-cloud-init.yaml` into its cloud-init user data field (`cloudInit.userData` in the API). If the specification already has user data, merge the `write_files` and `runcmd` entries instead of replacing it.
3. Add the specification to a test copy of your scenario's package and deploy the test scenario.
4. Go to step "Verify" below.

## Path B. Ansible role and playbook

1. Upload the role. In the GUI this is the Ansible role upload form. With the API, `AnsibleRole:create` permission is required:

   ```bash
   curl -sS -X POST "$RANGEOS_API_BASE/v1/provisioning-service/ansible-role" \
     -H "Authorization: Bearer $RANGEOS_ACCESS_TOKEN" \
     -F name="NADF DNS seed" \
     -F file=@nadf_dns_seed.tar.gz \
     -F roleVariablesSchema="$(cat role-variables-schema.json)" \
     -F systemCpeUuids=<your Linux CPE UUID>
   ```

   The response holds the new role's `uuid`. The spec does not say which archive type RangeOS expects. If the upload is refused, look at an existing role's `filename` in your range to see the expected extension.
2. Open `ansible-playbook-create.json`. Replace `REPLACE_WITH_UPLOADED_ROLE_UUID` with that role's UUID and `REPLACE_WITH_TEST_VM_SPECIFICATION_UUID` with your test copy's UUID. Change `nadf_dns_seed_destination` if you want another folder, and add `"nadf_dns_seed_owner": "<learner account>"` inside `roleVariables` if the learner account should own the file.
3. Create the playbook (`AnsiblePlaybook:create`):

   ```bash
   curl -sS -X POST "$RANGEOS_API_BASE/v1/provisioning-service/ansible-playbook" \
     -H "Authorization: Bearer $RANGEOS_ACCESS_TOKEN" \
     -H "Content-Type: application/json" \
     --data @ansible-playbook-create.json
   ```
4. Add the playbook to the same test package (packages list `ansiblePlaybooks`) and deploy the test scenario. `python3 tools/rangeos-inventory.py --deployed` shows whether the deployed playbook reports `ready`.

## Verify (both paths)

Sign in to the VM console as the learner, then:

```bash
sha256sum /srv/nadf/DNS-Lab/03-dns.pcap
```

It should print `40fb8f26ecba79a85d6f2e5091a6fc36f392f64330ccebf599aa428a4c0b5000`. Open the file in Wireshark, apply the `dns` display filter, and check the question and answer from lesson 03.

## Snapshot, restore and reusable image

Each is a write on your range. `<rangeId>`, `<scenarioId>` and `<rangeVmId>` come from `--deployed --local-details`, which also shows whether `{scenarioId}` means the deployed scenario's `uuid`; the spec does not say.

1. Snapshot the clean, verified VM (`VirtualMachineSnapshot:create`). No request body is documented:

   ```bash
   curl -sS -X POST -H "Authorization: Bearer $RANGEOS_ACCESS_TOKEN" \
     "$RANGEOS_API_BASE/v1/manage/range/<rangeId>/scenarios/<scenarioId>/virtual-machine-snapshots/<rangeVmId>"
   ```

   Wait until `--deployed` shows the snapshot with `readyToUse: true`.
2. Test restore: change something as the learner (make a file), then restore (`VirtualMachineRestore:create`), and check the file is gone and the capture is still there:

   ```bash
   curl -sS -X POST -H "Authorization: Bearer $RANGEOS_ACCESS_TOKEN" \
     "$RANGEOS_API_BASE/v1/manage/range/<rangeId>/scenarios/<scenarioId>/<rangeVmId>/virtual-machine-restores/<snapshotName>"
   ```
3. Export the snapshot as a new disk image (`RangeVmExport:create`). The image name has no `.qcow2`:

   ```bash
   curl -sS -X POST -H "Authorization: Bearer $RANGEOS_ACCESS_TOKEN" \
     -H "Content-Type: application/json" \
     --data '{"virtualMachineSnapshotName": "<snapshotName>", "imageName": "nadf-dns-seed-linux"}' \
     "$RANGEOS_API_BASE/v1/manage/range/<rangeId>/scenarios/<scenarioId>/range-vm-exports"
   ```

   Do not print or save the export's response in full: it contains a bearer token and an upload URL.
4. Point a new VM specification's boot image at the exported image, deploy it fresh, and repeat "Verify". Only a fresh deployment that passes shows the image is reusable.

## Not yet known

- Whether RangeOS runs the playbook before or after cloud-init, and as which user.
- Which archive format the role upload accepts.
- Whether a snapshot can be used outside the deployment it was taken in.
- Whether an exported image works as a boot image without extra boot details.
