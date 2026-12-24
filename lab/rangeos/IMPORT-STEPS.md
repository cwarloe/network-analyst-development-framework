# Import NADF labs into a RangeOS range

Two labs are packaged:

| Lab | What it puts on a Linux learner VM |
|---|---|
| `dns-seed` | The lesson 03 capture `03-dns.pcap` in `/srv/nadf/DNS-Lab`, for Wireshark. |
| `dns-failure-lab` | The D2.3 DNS fault fixture, running as a loopback-only service on UDP `127.0.0.1:1053`. The learner queries it with `dig` (or `nslookup`). |
| `dns-http-lab` | The D3.1 DNS and HTTP fixture, running as a loopback-only service on UDP `127.0.0.1:1053` and TCP `127.0.0.1:18080`. The learner uses `dig` and `curl`. |
| `dns-range` | Three VMs: an authoritative DNS server, a caching resolver with a DNS packet capture, and a workstation making ordinary lookups, with five switchable cases. See "DNS range" below. |

**Status.** Routes, field names and required fields come from By Light's published v0.28.0 API specification. The Ansible roles and the D2.3 cloud-init file were tested on a disposable Ubuntu 24.04 systemd test machine, not on a range: clean install, second run changes nothing, service restart, crash recovery, reboot, a fresh machine started from a saved disk, the learner's own `dig` for all seven lesson queries, and the source hidden from the learner. Nothing here has been run against RangeOS itself. Work on copies you can throw away, never on a shared scenario or VM specification. Windows learner VMs are not covered by these files; use the manual steps in `lab/README.md` there.

## Files

Build from the repository root: `python3 lab/rangeos/build.py --out build/rangeos`. Each lab gets its own folder:

| File | What it is |
|---|---|
| `cloud-init.yaml` | Path A. Text for a VM specification's cloud-init user data. Runs once, at first boot. |
| `<role>.tar.gz` | Path B. The Ansible role, with its file (capture or fixture) inside `files/`. |
| `role-variables-schema.json` | Path B. The variable schema RangeOS asks for when you upload a role. |
| `ansible-playbook-create.json` | Path B. The playbook body. Replace the placeholders before using it. |
| `cmi5-course/` (D2.3 only) | RapidCMI5 course source for the learner module, generated from `lessons/dns-failure-lab.md`. |

## Terms

- **VM specification**: RangeOS's definition of a VM (image, CPU, memory, disks, networks, cloud-init). A scenario's package lists the specifications it deploys.
- **cloud-init / NoCloud user data**: a text block the guest reads at first boot. It only works if the guest image has cloud-init installed.
- **Ansible role / playbook**: a role is a folder of tasks, uploaded as an archive. A playbook resource ties roles, with their variables, to one VM specification.
- **CPE**: Common Platform Enumeration, a standard name for an OS such as Ubuntu 24.04. A role upload needs at least one CPE ID (`systemCpeUuids`) for the systems it supports. Pick your image's entry from your range's CPE list.
- **UUID**: the ID RangeOS gives every resource.
- **systemd service**: how Linux runs a background program and restarts it. The D2.3 fixture runs as the service `nadf-dns-failure-lab` under its own account `nadf-dnslab`, with no login, no home folder and no network access beyond loopback use.
- **Journal namespace**: the fixture writes its instructor log (every query it answered) to its own journal, `nadf-dns-failure-lab`, so it can be emptied before a snapshot without touching the rest of the VM's logs. The learner cannot read it.

## Step 0. Check the API

In a shell inside your approved environment, set `RANGEOS_API_BASE` (the API's https base URL) and `RANGEOS_ACCESS_TOKEN` (a token from your normal sign-in). Never put the token in a file. Then:

```bash
python3 tools/rangeos-inventory.py --provisioning
python3 tools/rangeos-inventory.py --deployed
```

The first lists VM specifications, images, playbooks and roles. The second lists what is deployed, with VM status and any snapshots. `HTTP 403` means your account lacks that permission, not an empty list.

## Let the script send the API calls

`tools/rangeos-provision.py` does Path B and the snapshot, restore, export and VM start/stop calls below without hand-editing JSON. It is a dry run unless you add `--apply`: it prints each request it would send and sends nothing. With `--apply` it needs the same two variables as step 0, prints only IDs and status fields, and never prints the export's token or upload URL.

```bash
python3 tools/rangeos-provision.py install-lab --lab-dir build/rangeos/dns-failure-lab \
  --vm-spec <test VM spec UUID> --cpe <Linux CPE UUID> --set REPLACE_WITH_LEARNER_ACCOUNT=<learner>
python3 tools/rangeos-provision.py add-to-package --package <test package UUID> --playbook <playbook UUID> --vm-spec <test VM spec UUID>
python3 tools/rangeos-provision.py snapshot --range <rangeId> --scenario <scenarioId> --vm <rangeVmId>
python3 tools/rangeos-provision.py restore  --range <rangeId> --scenario <scenarioId> --vm <rangeVmId> --snapshot <name>
python3 tools/rangeos-provision.py export   --range <rangeId> --scenario <scenarioId> --snapshot <name> --image nadf-d2-3-dns-failure-lab
python3 tools/rangeos-provision.py vm stop  --range <rangeId> --scenario <scenarioId> --vm <rangeVmId>
```

Run each without `--apply` first and read what it would do. `add-to-package` reads the package, adds the playbook and VM specification to its lists and writes back the other fields it read; use it only on a test copy of a package. The script follows the published contract and was tested offline against a stand-in, not a live range. For the three-VM DNS range, use Option 1 below or upload its five roles one by one.

## Path A. cloud-init (fewest moving parts)

1. Copy a Linux learner VM specification and give it a test name. For D2.3 the image needs `python3` and `dig` (Ubuntu package `bind9-dnsutils`); for the DNS seed it needs Wireshark.
2. Paste the whole of the lab's `cloud-init.yaml` into its cloud-init user data field (`cloudInit.userData`). If the specification already has user data, merge the `write_files` and `runcmd` entries instead of replacing it.
3. Add the specification to a test copy of your scenario's package and deploy the test scenario.
4. Go to the lab's verify section below. The D2.3 setup writes its own readiness result to `/var/log/nadf-dns-failure-lab.log`.

## Path B. Ansible role and playbook

1. Upload the role (`AnsibleRole:create`), in the GUI's role upload form or with the API:

   ```bash
   curl -sS -X POST "$RANGEOS_API_BASE/v1/provisioning-service/ansible-role" \
     -H "Authorization: Bearer $RANGEOS_ACCESS_TOKEN" \
     -F name="NADF D2.3 DNS failure lab" \
     -F file=@nadf_dns_failure_lab.tar.gz \
     -F roleVariablesSchema="$(cat role-variables-schema.json)" \
     -F systemCpeUuids=<your Linux CPE UUID>
   ```

   The response holds the role's `uuid`. The spec does not say which archive type it expects; if the upload is refused, look at an existing role's `filename` in your range.
2. In `ansible-playbook-create.json`, replace `REPLACE_WITH_UPLOADED_ROLE_UUID`, `REPLACE_WITH_TEST_VM_SPECIFICATION_UUID` and, for D2.3, `REPLACE_WITH_LEARNER_ACCOUNT` (the learner's Linux account, used only for the readiness check). D2.3 sets `requiresElevatedPrivileges: true` because it creates a service and an account.
3. Create the playbook (`AnsiblePlaybook:create`):

   ```bash
   curl -sS -X POST "$RANGEOS_API_BASE/v1/provisioning-service/ansible-playbook" \
     -H "Authorization: Bearer $RANGEOS_ACCESS_TOKEN" -H "Content-Type: application/json" \
     --data @ansible-playbook-create.json
   ```
4. Add the playbook to the test package (packages list `ansiblePlaybooks`) and deploy. `python3 tools/rangeos-inventory.py --deployed` shows whether the deployed playbook reports `ready`.

## Verify: DNS seed

As the learner: `sha256sum /srv/nadf/DNS-Lab/03-dns.pcap` should print `40fb8f26ecba79a85d6f2e5091a6fc36f392f64330ccebf599aa428a4c0b5000`. Open it in Wireshark, filter `dns`, and check lesson 03's question and answer.

## Verify: D2.3 DNS failure lab

As the instructor on the VM:

```bash
systemctl is-active nadf-dns-failure-lab
sudo python3 -I /opt/nadf/dns-failure-lab/dns-failure-lab.py verify
```

The second command prints eight `Ready:` lines and `Fixture readiness verified`. Then sign in as the learner and run the positive control from the lesson:

```bash
dig @127.0.0.1 -p 1053 +time=1 +tries=1 +norecurse +noedns portal.training.test. A
```

Expect `status: NOERROR` and `192.0.2.10`. On the test machine the learner's `dig` also gave NOERROR with an SOA for `archive` AAAA, an A of `192.0.2.20` for `archive` A, NXDOMAIN for `missing`, SERVFAIL for `reports`, a timeout for `backup` and REFUSED for `outside.test.`. Confirm the learner cannot read the fixture: `cat /opt/nadf/dns-failure-lab/dns-failure-lab.py` should fail with permission denied.

**Restart test.** `sudo systemctl restart nadf-dns-failure-lab`, then repeat the checks. Then stop and start the VM itself (in the GUI, or `POST .../range-vms/<rangeVmId>/stop` and `/start`) and repeat them again. The service starts on boot.

**Before a snapshot or a learner session**, empty the instructor log so the learner's session starts clean and the snapshot holds no earlier queries:

```bash
sudo journalctl --namespace=nadf-dns-failure-lab --rotate
sudo journalctl --namespace=nadf-dns-failure-lab --vacuum-time=1s
```

With Ansible, the same is `--tags clear-logs` on `lab/ansible/dns-failure-lab.yml`. Also check the learner's home folder holds no practice work: on the test machine, a file the learner made before the disk was saved was still there afterwards.

## Verify: D3.1 DNS and HTTP lab

As the instructor: `systemctl is-active nadf-dns-http-lab`, then `sudo python3 -I /opt/nadf/dns-http-lab/dns-http-lab.py verify`, which ends with `Both endpoints verified`. As the learner, the lesson's own commands should give orders NOERROR with HTTP 503, catalog NOERROR with HTTP 200 and reports NXDOMAIN with HTTP 200. The image needs `curl` as well as `dig`. After `systemctl restart`, allow up to a minute before it answers again (see `lab/README.md`). Clear the log before a snapshot with `journalctl --namespace=nadf-dns-http-lab --rotate` and `--vacuum-time=1s`. Do not put D2.3 and D3.1 on the same VM with the same ports.

## Snapshot, restore and reusable image

Each is a write on your range. `<rangeId>`, `<scenarioId>` and `<rangeVmId>` come from `--deployed --local-details`, which also shows whether `{scenarioId}` means the deployed scenario's `uuid`; the spec does not say.

1. Snapshot the clean, verified VM (`VirtualMachineSnapshot:create`; no request body is documented):

   ```bash
   curl -sS -X POST -H "Authorization: Bearer $RANGEOS_ACCESS_TOKEN" \
     "$RANGEOS_API_BASE/v1/manage/range/<rangeId>/scenarios/<scenarioId>/virtual-machine-snapshots/<rangeVmId>"
   ```

   Wait until `--deployed` shows it with `readyToUse: true`.
2. Test restore. As the learner, make a file and run a few queries. Then restore (`VirtualMachineRestore:create`):

   ```bash
   curl -sS -X POST -H "Authorization: Bearer $RANGEOS_ACCESS_TOKEN" \
     "$RANGEOS_API_BASE/v1/manage/range/<rangeId>/scenarios/<scenarioId>/<rangeVmId>/virtual-machine-restores/<snapshotName>"
   ```

   Check the file is gone, the service is active and the lab's verify steps pass again.
3. Export the snapshot as a disk image (`RangeVmExport:create`; image name without `.qcow2`):

   ```bash
   curl -sS -X POST -H "Authorization: Bearer $RANGEOS_ACCESS_TOKEN" -H "Content-Type: application/json" \
     --data '{"virtualMachineSnapshotName": "<snapshotName>", "imageName": "nadf-d2-3-dns-failure-lab"}' \
     "$RANGEOS_API_BASE/v1/manage/range/<rangeId>/scenarios/<scenarioId>/range-vm-exports"
   ```

   Do not print or save the full response: it contains a bearer token and an upload URL.
4. Point a new VM specification's boot image at the exported image, deploy it fresh and repeat the lab's verify steps. Only a fresh deployment that passes shows the image is reusable.

## RapidCMI5 and Moodle (D2.3)

The repository's `D2.3 RapidCMI5 package` workflow builds `nadf-d2-3-dns-failure-lab-cmi5.zip` with By Light's public v0.28.0 builder, and keeps it as a 30-day download on the workflow run. The first build passed its checks: one course, one AU with move-on `CompletedOrPassed`, about 6 MB, no reviewer material. The AU has five slides (task, worked example, guided practice, independent investigation, submit your handoff). It has no quiz and no scenario attached.

1. **Content check in a test Moodle course.** Add the ZIP as a cmi5 activity (`mod_cmi5`) and launch it as a test learner. Record the Moodle release and the installed versions of `mod_cmi5`, `local_rapidcmi5` and `local_rangeos`.
2. **Handoff activity.** Add a Moodle Assignment beside it for the incident handoff. The reviewer adds the server-side observation as feedback, and the learner submits a revision. Keep the first submission. This is the D2.3 evidence; cmi5 completion is not.
3. **Attach the scenario, inside your environment only.** Either open the course in the connected RapidCMI5 editor, add a Scenario activity (Individual Training) with your test scenario and Publish Course, or copy `cmi5-course/course_meta.local.example.yaml` to `course_meta.local.yaml`, fill in the scenario UUID and name, and build with the builder there using `--course-meta course_meta.local.yaml`. The builder docs say `scenarioOverride` adds a scenario slide to every AU. The editor's Publish Course also tries to register the AU-to-scenario mapping; the builder's own options for that are `--apply-au-mappings` and `--generate-tf`. Never commit the filled file.
4. **Learner run.** With a fresh test registration, check the learner reaches the scenario's VM, runs the lesson queries, returns to the module and submits the handoff in the assignment. Then restore the VM and check the next registration starts clean.

## DNS range (three VMs)

The range needs three Ubuntu 24.04 VMs on one isolated network: `auth`, `resolver` and `client`. Their images need `python3`, and either a package mirror or `bind9`, `unbound`, `tcpdump`, `nftables` and `bind9-dnsutils` already installed (then set `nadf_dns_apt_update` to `false`). The service names in the zone (`portal`, `files` and so on) point at one address you choose, `web`; nothing has to answer there for DNS practice.

**Option 1. Run Ansible from a range machine (tested shape).** Give one VM on the range Ansible and SSH access to the three, copy `lab/ansible/inventories/dns-range.example.ini`, fill in the addresses, and run `lab/ansible/dns-range.yml` as in `lab/README.md`. This is the same playbook the local test ran.

**Option 2. RangeOS playbook resources.** The `dns-range` folder has five role archives under `roles/` and one playbook body per VM: `ansible-playbook-auth.json`, `ansible-playbook-resolver.json`, `ansible-playbook-client.json`.

1. Upload each role archive as in Path B step 1. The five roles are `nadf_dns_authoritative`, `nadf_dns_resolver`, `nadf_dns_sensor`, `nadf_dns_client` and `nadf_dns_fault`. They have no variable schema file; leave that field empty or paste `{"type": "object"}`.
2. In each playbook body, replace the role UUID placeholders, the VM specification UUID, and the address placeholders: `REPLACE_WITH_RANGE_CIDR` (the range network, such as `10.20.0.0/24`), `REPLACE_WITH_AUTH_IP`, `REPLACE_WITH_RESOLVER_IP`, `REPLACE_WITH_SERVICE_IP` (`web`) and `REPLACE_WITH_CLIENT_IP` (used only by the lame-delegation case). In the resolver body, replace `REPLACE_WITH_ANALYST_ACCOUNT` with the account that will read the captures; the role creates it if it does not exist.
3. Create the three playbooks and add them to the test package with the three VM specifications. The workstation's readiness check waits up to a minute for the other two; if RangeOS provisions the client long before the servers are up, it may report not ready. Rerun its playbook once the other two are ready.
4. To change the case, change `nadf_dns_fault` in all three playbooks to the same value and reapply them, or use Option 1 with `-e nadf_dns_fault=<case>`.

Verify, as the analyst on the resolver VM: `ls /var/lib/nadf/pcap` shows capture files and `tcpdump -nr <newest file> | head` shows the workstation's lookups. From the client VM, `dig @<resolver> portal.corp.test A` should give NOERROR in the `none` case. The [case table](../dns-range-cases.md) lists what each case returned on the test range.

## Not yet known

- Whether RangeOS runs the playbook before or after cloud-init, and as which user.
- Which archive format the role upload accepts.
- Whether a snapshot can be used outside the deployment it was taken in, and whether an exported image boots as-is.
- Whether `scenarioOverride` alone links the AU to a deployable scenario, or the AU mapping is also needed. The builder does accept it: with a placeholder UUID it added a scenario slide (a `:::scenario` block holding the UUID and name) to the AU.
- In what order RangeOS provisions the three DNS range VMs, and whether its network passes ICMP the way the test containers did.
