# The capture lab

Every capture this project ships is generated here and validated before it is used.

## No existing lab? Rent one private Import node

Follow the [verified Security Onion Import setup](security-onion-setup.md) for Contabo provisioning, the ISO and VNC installer, the setup wizard, console access, and a first DNS import. If you already have an authorized Import lab, start with [First Hunt](../lessons/dns-first-hunt.md) or open the [indexed investigations](#indexed-investigations).

## Stage a DNS capture on a learner VM

This small provisioning pilot prepares an existing authorized Windows or Linux learner VM with Python 3 and an approved packet-analysis tool (e.g., Wireshark). Copy [the setup script](prepare-dns-vm.py) and the committed [DNS capture](../assets/pcaps/03-dns.pcap) into the guest via the approved provisioning/file delivery path. No internet download or administrator access is needed by the script. Review the source and choose a path writable and readable by the intended learner, not an instructor-only home directory.

From the guest, using the actual paths where you placed the two files (example relative paths):

```bash
python3 prepare-dns-vm.py --source 03-dns.pcap --destination DNS-Lab
python3 prepare-dns-vm.py --verify-only --destination DNS-Lab
```

On Windows with Python Launcher, replace `python3` with `py -3`. If Python is not approved or available, adapt the same copy-and-digest operation using native PowerShell. The script pins the exact original capture digest, is repeatable and refuses to replace a different file. It exits nonzero for missing/mismatched data; verify-only writes nothing. It does not install Wireshark, run an import, configure networking or reset work. It is not a learner assessment.

Sign in as the learner, check that Wireshark can open `DNS-Lab/03-dns.pcap`, apply the DNS display filter, and confirm the expected question/answer evidence from [lesson 03](../lessons/03-names-and-expectations.md). This is a packet-analysis workstation pilot, not a Security Onion indexed investigation. Before accepting a snapshot or exported image, repeat the readiness check after restoration or on a new deployed instance, confirm intended permissions and isolation, and keep learner-specific work outside the reusable image. Provision unique per-learner data after deployment where required; verify access before releasing the lab. Only use authorized disposable test VMs; do not change shared images, credentials or security settings. The Python file-staging checks passed locally on Linux; Windows, the analysis tool, and RangeOS snapshot/deployment are still to be tested.

### The same step as an Ansible role (Linux guests)

[`ansible/roles/nadf_dns_seed`](ansible/roles/nadf_dns_seed) does what the script does: it checks the controller copy against the pinned digest, creates the destination, copies the capture without replacing an existing file, and fails if what is there is not the pinned file. `tasks_from: verify` is the read-only readiness check. From the repository root, against an approved inventory of disposable test VMs:

```bash
ANSIBLE_ROLES_PATH=lab/ansible/roles ansible-playbook -i <approved inventory> lab/ansible/dns-seed.yml -e nadf_dns_seed_destination=<learner dir>
ANSIBLE_ROLES_PATH=lab/ansible/roles ansible-playbook -i <approved inventory> lab/ansible/dns-seed.yml -e nadf_dns_seed_destination=<learner dir> --tags verify
```

Set `nadf_dns_seed_owner` to the learner account if the provisioning identity is not the learner. To package it as a RangeOS Ansible role archive, copy `assets/pcaps/03-dns.pcap` into the role's `files/` directory; the role's default source points there and the digest check rejects anything else. `meta/argument_specs.yml` lists the variables for the archive's variable schema. [`test_ansible_dns_seed.py`](test_ansible_dns_seed.py) applies it twice on localhost, checks the second run changes nothing, checks verify-only writes nothing, and checks it refuses to replace a different file; it is skipped where Ansible is not installed. Whether the RangeOS provisioning service runs it, in what order and as which user is still to be verified on a test range.

### Import files for a RangeOS range

[`rangeos/build.py`](rangeos/build.py) builds what a range needs for this step and for the [D2.3 lab](#run-the-controlled-dns-failure-lab): each role as an upload archive with its file inside, its variable schema, a playbook body with placeholders, and a cloud-init alternative. [`rangeos/IMPORT-STEPS.md`](rangeos/IMPORT-STEPS.md) walks through importing either one, verifying as the learner, then snapshot, restore and export to a reusable image. The routes come from the published v0.28.0 API and have not been run against a range yet.

## Run the controlled DNS failure lab

For [D2.3 — DNS failure patterns](../lessons/dns-failure-lab.md), use an approved disposable analyst VM with Python 3 and an actual DNS client: `dig` on Linux or `nslookup` on Windows. The [fixture](dns-failure-lab.py) is intentionally small: it answers real UDP DNS questions for controlled names under `training.test.`, including deliberate negative, failure and no-reply conditions. It is not a full resolver, cannot forward queries, and listens only on IPv4 loopback on an unprivileged port. No package install, service registration, DNS setting change or internet traffic is needed. Use the same VM for the server and client.

Stage the single Python file in an instructor/provisioning-owned location using an approved file delivery channel. Start in an instructor terminal (or supported local provisioning runner) that stays alive while the learner works:

```bash
python3 dns-failure-lab.py serve
```

Run a separate readiness check:

```bash
python3 dns-failure-lab.py verify
```

On Windows use `py -3` in place of `python3` when that launcher is available. Both use UDP port 1053; if it is already occupied, do not stop an unrelated service. Choose another approved high port using `--port` on both commands and give the learner that port. Serve fails if the normal port is already bound. Verify sends only small loopback test requests, fails when expected outcomes are missing and is not a learner assessment. Stop the serving terminal with Ctrl+C after the exercise. A running VM is not sufficient; check the learner's actual DNS client using the positive control before release. Run the server in a controlled per-instance process after deployment, not as part of a snapshot of a live running process. Restart from the same versioned source to reset. Store work separately; keep the server/source and logs out of the initial learner view.

Eight cases were verified locally through actual UDP request/reply traffic; duplicate bind, stopped-service detection and a separately constructed wire query were also checked. Native DNS clients, Wireshark, Windows execution and live RangeOS/Contabo provisioning still need the learner-context test. [Reviewer guide](../lessons/dns-failure-lab-reviewer.md) contains the expected fixture responses and feedback prompt; do not include it in initial learner materials.

### As code on a Linux learner VM

[`ansible/roles/nadf_dns_failure_lab`](ansible/roles/nadf_dns_failure_lab) replaces the instructor terminal with a loopback-only systemd service, `nadf-dns-failure-lab`, running under its own no-login account. The fixture sits in an instructor-owned folder the learner cannot read, and its query log goes to a separate journal namespace that `--tags clear-logs` empties before a snapshot or learner session. The role's readiness check runs the fixture's eight cases, then runs the positive control with the learner's own `dig` and confirms the learner cannot read the source. This path does register a service and an account, unlike the manual path above; use it only on authorized disposable VMs.

```bash
ANSIBLE_ROLES_PATH=lab/ansible/roles ansible-playbook -i <approved inventory> lab/ansible/dns-failure-lab.yml -e nadf_dns_failure_lab_learner_user=<learner>
```

Add `--tags verify` for the read-only check, `--tags clear-logs` before a snapshot, `--tags remove` to clean up. [`rangeos/build.py`](rangeos/build.py) also writes the same setup as cloud-init user data. [`ansible/test-in-systemd-container.sh`](ansible/test-in-systemd-container.sh) repeats the local test on a disposable Ubuntu 24.04 systemd container: clean install, second run unchanged, restart, crash recovery, reboot, the learner's `dig` for all seven lesson queries, a fresh machine from the saved disk, and removal. All passed, and the cloud-init file also passed on a first boot. That is local evidence only; RangeOS deployment, restore and Windows guests are still to be tested. The [D2.3 RapidCMI5 package](../.github/workflows/rapidcmi5-dns-failure-lab.yml) workflow builds the learner module for Moodle from the lesson; see the import steps for attaching a scenario inside the approved environment.

## Run the DNS and HTTP troubleshooting lab

For [D3.1 — Where did the request fail?](../lessons/dns-http-troubleshooting.md), stage [dns-http-lab.py](dns-http-lab.py) and [dns-failure-lab.py](dns-failure-lab.py) together in the approved instructor/provisioning directory of a disposable VM. The runner reuses the existing DNS wire fixture with lesson-specific records and adds a small HTTP endpoint. It listens only on IPv4 loopback, UDP 1053 and TCP 18080. No normal DNS configuration, external lookup, administrator access or persistent service installation is required. Both the learner and endpoints are on the same VM. Install nothing without the applicable approval: Python 3, a DNS client and curl are prerequisites.

Start the process using the approved runner or a private instructor terminal, and keep it running during the activity:

```bash
python3 dns-http-lab.py serve
```

From a separate instructor terminal:

```bash
python3 dns-http-lab.py verify
```

On Windows use `py -3` if available. If either assigned port is occupied, do not terminate another service. Choose authorized alternative high ports using `--dns-port` and `--http-port` for both commands and tell the learner. The runner binds both before announcing readiness and closes the first if the second fails. Stop with Ctrl+C. Re-run readiness after each launch/reset; preserve learner work separately. Do not include server logs and expected results in the learner view before initial submission. The [reviewer guide](../lessons/dns-http-troubleshooting-reviewer.md) lists case outcomes and the later evidence reveal.

The fixture was tested on Linux with actual UDP queries and actual HTTP requests, including native curl; both endpoints were rechecked after restart. Windows, native DNS tools, RangeOS/Contabo deployment and indexed Security Onion telemetry still need local verification. The next iteration can use conventional DNS and HTTP software with separately deployed client/server/sensor VMs; this single-VM pilot establishes the diagnostic task without making infrastructure availability a prerequisite for authoring.

### D3.1 as code on a Linux learner VM

[`ansible/roles/nadf_dns_http_lab`](ansible/roles/nadf_dns_http_lab) runs this fixture the same way the D2.3 role does: a loopback-only systemd service, `nadf-dns-http-lab`, under its own no-login account, with both scripts in an instructor-owned folder the learner cannot read and its log in a separate journal namespace. Readiness runs the fixture's own check, then the learner's own `dig` for `orders` and `curl` for the `catalog` health page. It uses the same DNS port as D2.3, so run one of the two per VM, or give one of them other ports.

```bash
ANSIBLE_ROLES_PATH=lab/ansible/roles ansible-playbook -i <approved inventory> lab/ansible/dns-http-lab.yml -e nadf_dns_http_lab_learner_user=<learner>
```

The same `--tags verify`, `clear-logs` and `remove` apply. After a restart the service can take up to about a minute to come back: the fixture deliberately refuses to reuse a busy address, and its HTTP port stays in TCP TIME_WAIT for a while after recent requests. The unit keeps retrying and the readiness check waits for it. On the disposable systemd container the learner's tools then gave orders NOERROR with HTTP 503, catalog NOERROR with HTTP 200 and reports NXDOMAIN with HTTP 200, as the reviewer guide expects. [`rangeos/build.py`](rangeos/build.py) writes its role archive and a cloud-init form, which also passed a first boot locally. Not yet run on RangeOS or Windows.

## Run the DNS timing pattern lab

For [D3.2 — Same count, different behavior](../lessons/dns-timing-patterns.md), stage [dns-failure-lab.py](dns-failure-lab.py) privately on the approved disposable analyst VM and provide only the standalone [dns-pattern-lab.py](dns-pattern-lab.py) to the learner. The emitter now needs only the local service, not its instructor-owned source. Require Wireshark with learner-context loopback capture access and a writable work folder; Python is only the bounded traffic emitter. Reuse the D2.3 DNS fixture on IPv4 loopback, UDP 1053. It answers ordinary A queries for three reserved lab names. Do not configure guest DNS or contact production services.

In the instructor/provisioning terminal, start the D2.3 fixture and verify the controls before the learner starts capturing:

```bash
python3 dns-failure-lab.py serve
python3 dns-pattern-lab.py verify
```

These run in separate terminals. Preflight Wireshark capture and decoding as the learner, using the assigned loopback interface and capture filter `udp port 1053 and host 127.0.0.1`. Start a fresh capture for each workload; in a separate lab terminal, run the corresponding emitter:

```bash
python3 dns-pattern-lab.py emit --window reference
python3 dns-pattern-lab.py emit --window comparison
```

Do not run the two commands into the same capture. After each window completes, stop and save that full capture under a unique PCAPNG filename. Use `py -3` on Windows when available; supply the same assigned `--port` to scripts and capture/display filters if different. Decode the lab UDP port as DNS in Wireshark if necessary; verify the display-filtered 24 queries and matching replies per capture. The emitter produces only traffic and a completion/error indication, no CSV or analysis dataset. The [reviewer guide](../lessons/dns-timing-patterns-reviewer.md) contains intended schedules and later context; keep separate initially. Preserve learner work separately from clean VM images; restart/verify after deployment.

Local Linux trial verified 48 successful UDP exchanges and contrasting arrival-log gaps; stopped-service and incomplete-window checks correctly refused success. These are server-side log checks, not packet-capture verification. Windows, actual Wireshark capture and decoding, RangeOS/Contabo deployment and Security Onion ingest remain unverified. Require the native tool as part of preflight. Do not substitute CSVs for capture work. For indexed work on a later unfamiliar case, provide a verified Security Onion import or standard-port sensor-visible traffic, not unsupported assumptions about loopback or nonstandard-port ingest.


## Build the isolated multi-VM DNS range

For independent DNS cases after D2.3 and D3.1, [`ansible/dns-range.yml`](ansible/dns-range.yml) builds three ordinary DNS machines on authorized, isolated, disposable range VMs: an authoritative BIND server for the synthetic zone `corp.test`, a caching Unbound resolver that refuses every name outside the range, and a workstation that looks up ordinary names about every 30 seconds. The resolver host also keeps a rolling two-hour port-53 capture in `/var/lib/nadf/pcap`, readable by the `nadf-analyst` group, for Wireshark or a Security Onion import (see [Working an import](../lessons/security-onion-groupby-primer.md) for importing a capture you copied off the range). Unlike the D2.3 fixture, these are standard DNS servers on a real network, and the roles install packages (`bind9`, `unbound`, `tcpdump`, `nftables`, `bind9-dnsutils`). On a range with no package mirror, bake those into the base image and add `-e nadf_dns_apt_update=false`.

Copy [the example inventory](ansible/inventories/dns-range.example.ini), set your range's addresses, then from a machine that can reach all three VMs:

```bash
ANSIBLE_ROLES_PATH=lab/ansible/roles ansible-playbook -i <inventory> lab/ansible/dns-range.yml -e nadf_dns_fault=none
ANSIBLE_ROLES_PATH=lab/ansible/roles ansible-playbook -i <inventory> lab/ansible/dns-range.yml -e nadf_dns_fault=<case> --tags verify
```

`nadf_dns_fault` picks the case: `none`, `auth-down`, `blocked-path`, `lame-delegation` or `missing-record`. Rerunning with another value switches the range to that case; `none` puts it back. The cases and the evidence each one produced are in the instructor-only [case table](dns-range-cases.md); keep that out of learner materials. [`ansible/test-dns-range-in-containers.sh`](ansible/test-dns-range-in-containers.sh) builds the range on three disposable systemd containers and runs every case, a reboot and the analyst's read of the capture. That passed locally; it is not a RangeOS test.

[`capture/`](capture/README.md) uses the same range to make graded packet captures for lessons: a baseline and each case at three noise levels, each checked against its case, with Zeek logs, extracted files and Suricata alerts derived from the pcap. Its README is instructor-only.

## Build the reusable analyst lab

New lessons should not need a new VM. The analyst lab has three layers, matching [Provision the lab before grading it](../AGENTS.md#provision-the-lab-before-grading-it):

| Layer | What it holds | Code |
|---|---|---|
| Base image | Wireshark and tshark, tcpdump, dig and nslookup, curl, OpenSSL, Python 3, ip, ss, ping, traceroute, mtr, netcat; the learner account in the `wireshark` group so it can capture without root; a `~/work` folder | [`ansible/roles/nadf_analyst_base`](ansible/roles/nadf_analyst_base) |
| Lesson stage | The evidence and fixtures for one stage of one lesson: captures staged read-only in `~/lesson`, captures recorded on the machine from a fixture's genuine loopback traffic, instructor fixtures as hidden loopback services, a phase such as before/after | [`ansible/roles/nadf_lesson`](ansible/roles/nadf_lesson) |
| Learner state | The learner's `~/work`, archived to a root-only `/var/lib/nadf/attempts/` file before every reset or stage change | the same role |

A lesson names one dataset per stage in a small spec, and the dataset catalog says what each dataset puts on the machine:

```yaml
# ansible/lessons/calibrated-handoff.yml
lesson: calibrated-handoff
environment: network-analyst-base
worked_example:
  dataset: story-only
guided_practice:
  dataset: handoff-case-a
independent_practice:
  dataset: handoff-case-b
tools: [wireshark, tshark, curl]
```

[`ansible/datasets.yml`](ansible/datasets.yml) defines `handoff-case-a` as the handoff fixture on ports 18086 and 18087 with phases `before` and `after`, plus a learner-side readiness check. Specs exist for [Episode 11, competing explanations](ansible/lessons/competing-explanations.yml), [the calibrated handoff](ansible/lessons/calibrated-handoff.yml), [D2.3](ansible/lessons/dns-failure-lab.yml), [D3.1](ansible/lessons/dns-http-troubleshooting.yml), [D3.2](ansible/lessons/dns-timing-patterns.yml) and [lesson 07 with D3.3](ansible/lessons/when-its-suspicious.yml). A new lesson needs a spec and, if its evidence is new, a dataset entry; expected results stay in the reviewer guide.

```bash
# Base image plus one stage
ANSIBLE_ROLES_PATH=lab/ansible/roles ansible-playbook -i <approved inventory> lab/ansible/analyst-lab.yml \
  -e nadf_analyst_user=<learner> -e nadf_lesson=calibrated-handoff -e nadf_lesson_stage=guided_practice
```

Rerun with another `nadf_lesson_stage` (or lesson) to move on: the learner's work is archived and cleared, the old fixtures are removed and the new stage is staged. Add `-e nadf_lesson_phase=after` to switch phase; that restarts the fixture and keeps the work. `--tags base` builds only the base layer for an image, `--tags verify` checks readiness without changes, `--tags reset` starts a new attempt at the same stage, `--tags collect -e nadf_lesson_collect_dir=<folder>` copies the archived attempts to the controller, and `--tags remove` takes the lesson off and keeps the archives. Every readiness check uses the learner's own tools as the learner: a loopback capture with `dumpcap`, the dataset's `dig` or `curl` checks, `tshark` on each staged capture, and a check that the fixture source is unreadable.

**Tested locally** with [`ansible/test-analyst-lab-in-container.sh`](ansible/test-analyst-lab-in-container.sh) on Ubuntu 24.04 systemd containers, December 25, 2026, all 49 checks passing: clean install and an unchanged second run; the learner's own loopback captures of the handoff case A before and after (TCP refusal, 403, 200) and case B; the phase change keeping work; the stage change and reset archiving it; D2.3 through the learner's `dig` (NOERROR, NOERROR, NXDOMAIN, SERVFAIL, no reply); D3.1 through `dig` and `curl`; D3.2 with 24 queries and 24 replies in the learner's capture; `07-suspicious.pcap` staged read-only, matching its pin, with the 40 TXT queries lesson 07 reports; Episode 11's `comparison-a.pcap` and `comparison-b.pcap` recorded on the machine from the explanation fixture (7 HTTP requests each, the report answered 202 and 403), kept on a rerun and recorded fresh on a reset; the fixture back after two reboots; collect and remove; and a fresh container from the saved base image staging a lesson with no package install, including from the packaged role archives with no repository on the machine. These are containers, not RangeOS VMs.

**Packaged for RangeOS, not yet run there.** The **RangeOS import files** workflow on GitHub (Actions tab, **Run workflow**) builds every lab and lesson into one download; locally, `python3 lab/rangeos/build.py --out build/rangeos --lesson <name>` writes `lesson-<name>/`: both role archives (the lesson's spec, catalog and files inside), their variable schemas, a base playbook body and one playbook body per stage whose parent is the base playbook. The intended use is one scenario per stage, each with the same analyst VM specification and its stage playbook, so a worked example, guided case and independent case are three scenarios on one image. Whether RangeOS runs a parent playbook before its child, and whether a stage change on a running VM should rerun the playbook or restore a clean snapshot first, are still to be checked on a range; [`tools/rangeos-provision.py`](../tools/rangeos-provision.py) does the uploads once you say yes for an environment.

**Proposed, not yet run:**

- **Security Onion import.** [`ansible/security-onion-import.yml`](ansible/security-onion-import.yml) copies a stage's `security_onion_import` captures to a Security Onion Import, Eval or Standalone node and runs the documented `so-import-pcap` once per file, printing each result link for the learner. Locally it ran against a stand-in `so-import-pcap` that only prints a link (copy, one run per file, link shown, a stage with no import skipped); it has not been run against a grid, and neither have [the manual steps](capture/SECURITY-ONION-IMPORT.md) it follows.
- **Windows analyst workstation.** [`windows/Install-NadfAnalyst.ps1`](windows/Install-NadfAnalyst.ps1) installs Wireshark, Python and OpenSSL with winget and checks readiness. It has not run on Windows. Npcap's free edition cannot be installed silently ("Silent install is available only for Npcap OEM", [Npcap Users' Guide](https://npcap.com/guide/npcap-users-guide.html)), so a Windows image needs Npcap installed once by hand, or an OEM licence. Windows lesson stages would use the same Python fixtures; a Windows counterpart of `nadf_lesson` is not written yet.
- **Return to RapidCMI5.** Console launch, return to instruction and completion are range-side checks in [the import steps](rangeos/IMPORT-STEPS.md).

## Without RangeOS or Moodle: one lab box

[`contabo/`](contabo/README.md) sets up one Ubuntu server (for example a Contabo Cloud VPS) as the whole lab: the analyst workstation, a desktop reached through SSH, the `nadf-lab` command for lesson stages, and the DNS range as containers on the same box. [`build-offline-lessons.py`](build-offline-lessons.py) turns the same lessons the Moodle packages carry into HTML pages to follow in a browser, each part showing its `nadf-lab` command; the **Offline HTML lessons** workflow builds them on GitHub.

## Why not just download a public dataset

[R004](../docs/research/R004-pcap-and-telemetry-sourcing.md) worked out which public corpora can lawfully be republished under this repository's license. The answer is: some of them, with citations. That research stands and those sources are still the right choice for lesson 07, where realistic attack traffic matters more than control.

For lessons 02, 03 and 04 — normal behavior, expected shapes, baselines — generating the traffic is simply better:

- **Ground truth is known.** The lesson can state what happened because the lab made it happen. An incidental public capture does not come with a correct answer.
- **The files are tiny.** Twenty packets instead of a gigabyte.
- **No license surface at all.** Nothing to cite, nothing to re-verify, nothing that changes terms next year.
- **A learner can regenerate them** and watch the same behavior occur live, which no downloaded file allows.

The traffic is real. Real sockets, real DNS resolvers on the public internet, a real TLS stack negotiating real ciphers. Nothing is synthesised packet by packet. What the lab controls is the *situation*, not the protocol behavior.

## The standard a capture has to meet

**A capture is usable if the tools a learner will point at it can read it. All of them.**

1. **Checksums must verify**, computed by the validator itself rather than asked of a tool. See below for why that distinction is not pedantry.
2. **Wireshark must dissect it cleanly** — the protocol is recognized, no malformed packets.
3. **Zeek must parse it into logs** — a DNS capture produces a `dns.log`, a TLS capture produces `ssl.log` and `x509.log`, and the fields an analyst would pivot on are populated.

The validator asserts on Zeek's **native** field names (`id.orig_h`, `conn_state`) because it runs Zeek directly. That is deliberate and should not be "corrected" to the Security Onion names — those are produced later, by the Elasticsearch ingest pipeline, which the validator does not run. The lessons use the Security Onion names because that is what an analyst searches; see [`lessons/field-names.md`](../lessons/field-names.md).

The second check is the one that decides. The target environment for this material is Security Onion with the Elastic stack, where analysts work in Hunt and Dashboards against Zeek logs and only pivot to the packets when the logs raise a question. A capture that Wireshark renders beautifully but Zeek will not parse is **invisible** in that workflow. It teaches nothing, because nobody would ever find it.

This applies regardless of where a capture came from. A file pulled off a production tap that Zeek chokes on is a bad file for training purposes. Real is not the standard; **ingestible and correctly interpreted** is the standard. Begin with the end in mind: the end is a searchable event in the console.

Anonymization has to respect this too. Rewriting addresses is fine; rewriting them into something Zeek then misreads is not. That is why the rewriter recomputes checksums rather than leaving them stale, and why validation runs after anonymization rather than before.

## The captures

| File | Lesson | What it contains | Stable across runs? |
|---|---|---|---|
| `02-conversation.pcap` | [02](../lessons/02-reading-a-conversation.md) | Two TCP+HTTP conversations, one `200` and one `403`, full handshake to teardown | Yes |
| `03-dns.pcap` | [03](../lessons/03-names-and-expectations.md) | Eight live lookups against `1.1.1.1` — CNAME chains, TTL asymmetry, AAAA, and a NOERROR/no-answer response | **No** |
| `04-tls.pcap` | [04](../lessons/04-what-encryption-hides.md) | One TLS 1.2 and one TLS 1.3 handshake from a client that offered both identically | Shape yes, certificate dates no |
| `06-failures.pcap` | [06](../lessons/06-when-it-breaks.md) | Four faults: refused, dropped, reset mid-transfer, slow-but-correct | Yes |
| `06-fragmentation.pcap` | [06](../lessons/06-when-it-breaks.md) | A DNS query too large for the path MTU, fragmented by the real stack | Shape yes, `ip.id` no |
| `07-suspicious.pcap` | [07](../lessons/07-when-its-suspicious.md) | Two shape-identical beacons, a tunnelling-shaped DNS stream, one bulk upload | Mostly — connection counts can vary by one |

Total: about 128 KB.

`03-dns.pcap` is the one that genuinely drifts, because it queries the real internet. Regenerate it and you will get different addresses, different TTLs, and possibly a different cache node answering — which is exactly what [lesson 03](../lessons/03-names-and-expectations.md) is about, but it does mean the specific values quoted in that lesson will no longer match the file. If you regenerate, reread the lesson against the new capture and update the numbers.

`04-tls.pcap` regenerates its certificate each run, so the validity window moves. The handshake structure — which messages are visible in 1.2 and which vanish in 1.3 — does not.

Client source ports are pinned for exactly this reason: the lessons quote port numbers, and ephemeral ports would otherwise change on every run.

## Running it

```bash
# generate (needs root for tcpdump, and outbound DNS for lesson 03)
sudo python3 lab/generate-captures.py assets/pcaps

# validate -- must pass before anything is committed
python3 lab/validate-captures.py assets/pcaps

# check every relative link in the repository still resolves
python3 lab/check-links.py
```

`validate-captures.py` exits **1** when a check genuinely fails and **2** when zeek or tshark are missing, because those are different situations. A missing tool means *this machine cannot verify the captures*, which says nothing about the captures. Only the checksum column runs without external tools — it is pure Python and works anywhere, including Windows.

Both checks run automatically on every pull request via [`.github/workflows/checks.yml`](../.github/workflows/checks.yml), which pins the `zeek/zeek:7.0.4` container — the same version the captures were validated against, so a red build means a real regression rather than a version difference.

`validate-captures.py` finds Zeek on `PATH`, at `$ZEEK`, or in the usual install prefixes, and prints the Zeek and tshark versions it used before running. If a check ever disagrees between two machines, those two lines are the first thing to compare.

Requirements: `tcpdump`, `openssl`, `python3`, `tshark`, and — for the check that counts — `zeek`.

The validator looks for `zeek` on `PATH` and then at `/opt/zeek-install/bin/zeek`. If Zeek is missing it says so and fails, rather than passing quietly on the Wireshark half alone. A green Wireshark check with no Zeek check is not a pass.

Zeek is not in the Ubuntu repositories. Install it from the [official packages](https://zeek.org/get-zeek/), or build from source if your network policy blocks the package repository:

```bash
git clone --recursive --depth 1 --branch v7.0.4 https://github.com/zeek/zeek.git
cd zeek && ./configure --prefix=/opt/zeek-install --build-type=Release \
    --disable-zeekctl --disable-auxtools
make -j"$(nproc)" && make install
```

Build dependencies on Ubuntu: `cmake make g++ bison flex libpcap-dev libssl-dev zlib1g-dev python3-dev swig`. It takes a while.

The generator produces DNS by querying `1.1.1.1` live, so lesson 03's capture differs slightly every run: different addresses, different TTLs, different cache nodes answering. That is a feature. The lesson is about what varies legitimately, and a regenerated capture demonstrates the point rather than describing it. If you regenerate it, the specific values quoted in [lesson 03](../lessons/03-names-and-expectations.md) will no longer match, and the lesson text needs updating to whatever the internet said that day.

The HTTP and TLS captures are deterministic in shape and safe to regenerate.

## What gets rewritten

Loopback captures are rewritten into RFC 5737 documentation ranges so they read as a conversation between two hosts:

| | |
|---|---|
| Client | `192.0.2.10`, MAC `00:1c:42:1a:2b:3c` |
| Server A | `198.51.100.20` |
| Server B | `198.51.100.30` |
| Ports | `8080` → `80`, `8443`/`8444` → `443` |

Addresses, ports and MACs change. Timing, sequence numbers, payloads, TLS records and protocol behavior do not. IP and TCP checksums are recomputed so the result verifies clean.

The DNS capture is not rewritten. It was taken on a real interface whose address is already in `192.0.2.0/24`, and the resolvers in it are public infrastructure.

## The impairment captures — needs a machine you have root on

`06-latency.pcap` and `06-loss.pcap` do not exist yet. They are the packet loss and induced latency [lesson 06](../lessons/06-when-it-breaks.md) declares as gaps, and producing them needs `NET_ADMIN` and the `sch_netem` kernel module — neither available where the rest of this lab was built.

[`generate-impairment.py`](generate-impairment.py) produces them. It is deliberately a separate script so the main generator never fails on a machine without netem.

```bash
sudo python3 lab/generate-impairment.py
```

**It has to be Linux.** Network namespaces, veth pairs and netem are kernel features, and there is no Windows or macOS equivalent that produces these captures. **WSL2 does not work either** — the stock WSL kernel is built without `sch_netem`, so `tc qdisc add ... netem` fails with *"Specified qdisc not found"*. Closing that needs a custom WSL kernel build, which is more work than the captures are worth. Any ordinary Linux box or a small cloud VM does it; Ubuntu images ship netem by default.

The script checks the platform first and says all of this rather than failing obscurely.

**You do not need zeek or tshark to produce them.** Generate, commit, push — CI runs the full gate. Installing Zeek locally just to check your own captures is a waste of an afternoon.

**What it touches: nothing of yours.** All traffic runs between a veth pair with one end inside a dedicated namespace called `nadf-lab`. Real interfaces, routes and firewall rules are never modified, and the namespace is torn down on exit including on error or Ctrl-C. If a namespace by that name already exists it refuses to run rather than clobbering it.

It checks its prerequisites before building anything, so on a machine without netem it prints what is missing and exits without creating a namespace.

If netem is missing on Debian or Ubuntu:

```bash
apt-get install linux-modules-extra-$(uname -r) && modprobe sch_netem
```

The two cases:

| Capture | Impairment | What it should show |
|---|---|---|
| `06-latency.pcap` | `netem delay 200ms 20ms distribution normal` | A 200 ms gap **in the handshake** — SYN to SYN-ACK — not between request and response |
| `06-loss.pcap` | `netem loss 12%` on a 40 KB transfer | Retransmissions and duplicate ACKs |

The latency case is the one worth having. Lesson 06 already teaches a four-second delay that is entirely the application's fault, with the network delivering in 0.2 ms. This is the counterpart: the same user complaint, with the delay genuinely in the path. Put side by side, the discrimination is visible in one field — where the gap falls.

Addresses are `192.0.2.10` for the client and `198.51.100.60` for the server, matching the rest of the captures, so no rewriting is needed. Checksum offload is disabled on both veth ends and `fix_checksums()` runs anyway, for the reason recorded above.

### Exact steps

On any Linux box or small cloud VM, from a clone of this repository:

```bash
# 1. prerequisites (Debian/Ubuntu; skip what you already have)
sudo apt-get update && sudo apt-get install -y iproute2 tcpdump python3
sudo apt-get install -y linux-modules-extra-$(uname -r)   # only if netem is missing
sudo modprobe sch_netem

# 2. confirm netem exists -- prints nothing and exits 0 if it is there
sudo tc qdisc add dev lo root netem delay 1ms && sudo tc qdisc del dev lo root

# 3. generate
sudo python3 lab/generate-impairment.py

# 4. check the two files appeared, and that they are not empty
ls -la assets/pcaps/06-latency.pcap assets/pcaps/06-loss.pcap

# 5. commit and push -- CI runs the full gate
git add assets/pcaps/06-latency.pcap assets/pcaps/06-loss.pcap
git commit -m "lab: add the impairment captures"
git push
```

If step 2 fails with *"Specified qdisc not found"*, netem is genuinely absent and step 1's module install did not take. Do not proceed — the script will refuse anyway.

**Then tell me it is pushed.** I do not need anything else. `EXPECTED` in [`validate-captures.py`](validate-captures.py) already carries provisional entries for both files, deliberately loose because under heavy loss the transfer may not complete. I will tighten them against what the captures actually contain, then write the two cases into lesson 06 and remove the declared gap from the lesson and the roadmap.

If anything in the run looks odd — a warning, a namespace that would not tear down, a capture that seems too small — paste the terminal output rather than summarising it. The script prints what it did at each stage.

## Sourcing real adversary traffic for lesson 07 — needs a normal connection

[Lesson 07](../lessons/07-when-its-suspicious.md) runs on lab-generated shapes and says so in its own text. Reworking it against genuine captured intrusion traffic is the natural next version, and the blocker is not the download.

**[R004](../docs/research/R004-pcap-and-telemetry-sourcing.md) requires re-reading the source's current terms page before any capture ships, and every cleared source of adversary traffic is unreachable from this build environment.** Asserting a licence position from a page nobody can open is the exact failure that record exists to prevent. From an ordinary connection the verification takes minutes.

**Be clear about the size of this.** It is not a drop-in file swap. Lesson 07's argument rests on three behaviours — a regular beacon, a high-rate DNS channel, and a bulk upload — converging on **one domain**, with a second shape-identical beacon that does not. Real captured traffic will not have that structure to hand. The lesson gets rebuilt around whatever the real data actually shows, which may be a better lesson or a differently-shaped one.

### Exact steps

1. **Open the specific dataset page**, not the site FAQ. CIC's IDS2017 family is R004's primary cleared source; Stratosphere/CTU-13 is the moderate-confidence alternative for botnet and beaconing traffic.
2. **Complete R004's pre-flight**, which is five items and lives in [that record](../docs/research/R004-pcap-and-telemetry-sourcing.md#before-shipping-any-capture-file). Item 2 is the one that actually needs you: confirm the redistribution grant appears on **the dataset's own page**, not only in a site-wide FAQ. R004 flags this as unverified.
3. **Copy the operative licence sentence verbatim**, plus the page URL and the date you read it. Paste it to me. This is the single thing I cannot obtain.
4. **Copy the required citation** — CIC asks for the dataset *and* its research paper.
5. **Download** whichever file the page describes as containing the activity you want.
6. **Do not trim it yourself.** Send me the filename, its size, and the dataset page URL, and I will work out which excerpt teaches the point. Trimming to the smallest useful excerpt is R004 item 5 and it needs to be driven by what the lesson needs.
7. **If the file is too large to hand over**, run `capinfos <file>` and `tshark -r <file> -q -z conv,tcp | head -40` and paste both. That is usually enough for me to pick a window, after which you can cut it with `editcap -A <start> -B <end>`.

### What I need from you, minimally

The licence sentence, its URL, the date read, the required citation, and enough of the capture's shape to choose an excerpt. With those five things I can do the rest: trim, check for residual identifiers, run the validation gate, rewrite the lesson, and record the citation in it.

Without the first three, nothing ships — that is R004's rule, not a preference.

## Checking the lessons against the tools

`check-lesson-commands.py` runs every `tshark` and `zeek` command printed in a lesson and compares the block underneath it against what the command really produces.

```
$ python3 lab/check-lesson-commands.py
9 commands ran, 0 failed, 3 output blocks not machine-checkable
```

It exists because an adversarial re-read found five defects in the lessons and **four of them were the same mistake**: a claim about what a tool shows, written from memory instead of from a run. A `connection.history` column holding packet counts. A frame listed with five records where the capture has six. A command printing output that command cannot produce.

Two checks per command:

- **runs** — exits 0 and produces something. Catches a renamed field, a moved capture, a filter that stopped parsing between tshark versions. For `zeek`, which prints nothing, the logs it writes are the output.
- **matches** — every value shown in the block underneath really appears in the command's output. Prose words are dropped, so an annotated block still gets its data checked.

**The adjacency rule, and its limit.** Only a block sitting directly under the command with nothing in between is treated as that command's output. A block separated by prose is usually something else — a Security Onion view of the same data, an aggregate, a reformatted summary — and guessing would produce false failures on lessons that are perfectly correct. Those are reported as not checkable and counted, rather than passed over silently.

So this would **not** have caught the worst of the five defects in the form it originally shipped, because a paragraph sat between the command and the block it was wrong about. It catches that defect now, because fixing it moved the output under its own command. That is the honest scope: it locks in correctness rather than discovering it, and it makes drift after a capture is regenerated impossible to miss.

Verified against three seeded defects before it was committed: a wrong value in an output block, a field name that does not exist, and a stale value left behind after a capture changes. All three fail the check.

## Adding a capture

1. Add a generator function to `generate-captures.py`.
2. Add an entry to `EXPECTED` in `validate-captures.py` naming the Zeek logs it must produce and the fields that must be populated.
3. Run both. If validation fails, the capture is wrong — fix the capture, not the expectation.

### Why the checksum check does its own arithmetic

The first time CI ran, it failed on `03-dns.pcap`: sixteen packets with bad UDP checksums. The same file had passed locally minutes earlier.

Neither machine was lying. **tshark 4.2.2 reported every UDP checksum in that file as good; tshark 4.0.17 reported every one as bad.** Computing them by hand settled it — the 4.0.17 verdict was correct and the file was genuinely defective. The DNS capture is the only one taken on a live interface rather than loopback, and it was the only one that never went through the rewriter, so nothing had ever recomputed its checksums.

Two things came out of that, and both are now in the code:

- `fix_checksums()` runs over the DNS capture, so live-interface artifacts do not ship.
- The validator computes checksums itself instead of asking tshark. A gate that trusts one tool's verdict is only as strong as that tool's version, and arithmetic does not have versions.

It is worth noticing what nearly happened. A defective file passed a green local check for several hours because the tool consulted happened to be wrong about it. That is the same failure the lessons keep pointing at — a confident, correct-looking answer to a question the instrument could not actually settle.

The gate has already earned itself three times. It caught a `403` response advertising `Content-Length: 43` for a 44-byte body, and it caught plaintext HTTP mapped to port 443, which made Zeek run the SSL analyzer and log a protocol violation that was an artefact of the anonymization rather than anything in the traffic. Both would have shipped as "looks fine in Wireshark."


## Indexed investigations

Use the [import guide](../lessons/security-onion-groupby-primer.md) in your Security Onion Console. Start with [First Hunt](../lessons/dns-first-hunt.md), then import [Investigation 06](../lessons/06-application-investigation.md) and [Investigation 07](../lessons/07-outbound-investigation.md) as separate cases. Each case includes its original capture window and a reviewer companion. The companions record packet observations and identify the searches and indexed results still to verify on 3.4.0. The capture validation gate above tests packet dissection and native Zeek output.

## Build the portable DNS cmi5 course

The [DNS course workflow](../.github/workflows/rapidcmi5-dns-course.yml) builds the nine native-tool DNS lessons into one cmi5 ZIP (`nadf-dns-native-course-cmi5.zip`) using the official pinned RapidCMI5 v0.28.0 player and builder. It has three blocks, nine AUs, and the two pinned NADF packet captures. The Wireshark DNS sample used for D2.2 is still assigned separately. Lab fixtures and reviewer answers stay outside the learner package. No RangeOS credentials, scenario overrides, or VM provisioning are required to build it.

For a local source-only build, run from the repository root:

```bash
python3 lab/build-dns-course.py build --out build/dns-course
python3 -m unittest discover -s lab -p test_dns_course.py -v
```

Use [By Light's documented builder](https://github.com/ByLightSDC/rapidcmi5/blob/v0.28.0/apps/cmi5-builder/docs/docker.md) with that source folder, `--convert`, and `--course-meta` pointing to its `course_meta.yaml`. The GitHub workflow instead builds the same official release from source and checks the actual ZIP for its course ID, nine unique AUs with launch paths, expected learner content, and byte-identical PCAPs. It publishes the validated ZIP as a workflow artifact; download and extract the outer GitHub artifact archive, then upload the inner intact cmi5 ZIP to a test Moodle cmi5 activity. This package has its own course ID, distinct from the earlier single-lesson D2.3 pilot.

The [first integrated package build](https://github.com/cwarloe/network-analyst-development-framework/actions/runs/51521389242) succeeded: 53 source slides, nine AUs in three blocks, valid course manifest and launch paths, and both capture hashes preserved. The workflow artifact is versioned by build commit; if expired, run the workflow again. The ZIP has not yet been imported and exercised in Moodle.

The LMS records player completion, not the quality of the real-tool task. Use a separate approved submission method and reviewer feedback. Before assigning each AU, verify the actual learner VM, assigned fixture or capture, Wireshark, and/or Security Onion import scope as described in the corresponding lesson and reviewer guide. The included capture links supplement, not replace, staging the files on the learner VM; verify the player can open/download them when testing Moodle. This is a portable instructional package, not a scenario deployment or a validated learner trial.

### Native-tool regression tests

Run `python3 -m unittest discover -s lab -p test_dns_live_labs.py -v` on a disposable development VM to exercise D2.3, D3.1 and D3.2 with actual loopback sockets and native curl (if installed). These tests use dynamically assigned high ports, terminate fixture processes, check DNS replies and deliberate timeout, HTTP status, timing workload counts, and absence of generated learner datasets. They do not change host DNS or require a RangeOS API.

The [native-tool CI workflow](../.github/workflows/dns-live-tools.yml) additionally installs dig, tcpdump and tshark on a disposable Ubuntu runner, uses native dig for the fault patterns and performs bounded loopback captures of both timing windows. It dissects the actual saved packets with tshark, verifies paired DNS IDs/ports, counts and gap differences. The capture command uses sudo only on the disposable runner; this is not permission to alter a learner or client system. A passing CLI test is not a Wireshark GUI, Windows, Security Onion ingest, or Moodle/RangeOS learner trial.

The [first native-tool CI run](https://github.com/cwarloe/network-analyst-development-framework/actions/runs/51521772713) passed its socket tests and packet-capture step. Actual native dig distinguished NOERROR with an A record, NODATA, NXDOMAIN, SERVFAIL and timeout. Native tcpdump/tshark matched 24 requests and 24 responses per window (8 per name); measured control gaps were approximately 1.000 s in the reference and 0.200 s / 4.400 s in the comparison. These are measured CI packet times, not expected exact learner results. Wireshark GUI and Security Onion learner-context validation remain outstanding.

The [follow-on native TCP/HTTP regression](https://github.com/cwarloe/network-analyst-development-framework/actions/runs/51522352156) also passed: tcpdump captured both actual curl requests and tshark confirmed TCP establishment and decoded the HTTP 200/503 statuses on their respective streams. The [live conversation lesson](../lessons/tcp-http-live-conversation.md) uses these same observed behaviors; learner GUI, indexed import and review remain separate checks.

## Run the live TLS visibility lab

For [Live TLS visibility](../lessons/tls-live-visibility.md), stage [tls-visibility-lab.py](tls-visibility-lab.py) in an instructor-owned directory on an authorized disposable learner VM. Requirements: Python 3 built against OpenSSL with TLS 1.3 support; `openssl` CLI for certificate generation; native curl and Wireshark with loopback capture access. On Windows, Python and OpenSSL must be on PATH and the installed curl backend must support the scoped certificate file; preflight separately. No sudo, external requests, system trust-store updates, DNS changes, or privileged ports are required.

In an instructor terminal, choose a fresh public certificate path accessible to the learner (the parent directory must already exist):

```bash
python3 tls-visibility-lab.py serve --cert /path/to/learner/lab-cert.pem
```

On Windows use `py -3` where available and the authorized learner work path. The two listeners bind only `127.0.0.1:18442` (TLS 1.2) and `127.0.0.1:18443` (TLS 1.3); optional `--tls12-port` and `--tls13-port` select distinct high ports when needed. It generates a fresh short-lived self-signed certificate for `files.training.test`, shared across the listeners. Only the public PEM is written to the specified output; the private key is kept in a temporary instructor directory and deleted on normal exit. Do not include private keys in snapshots or use the cert for a production service. The command refuses to overwrite an existing cert. Use a new output name for each fresh session; preserve earlier public certs with prior evidence if needed and tell the learner which file to use.

In a second terminal, verify actual HTTPS with the same certificate file and ports:

```bash
python3 tls-visibility-lab.py verify --cert /path/to/learner/lab-cert.pem
```

Stop the server with Ctrl+C. For a reset, restart with a fresh certificate path and verify again. The course's native curl command trusts only the specified certificate for that request; never install the public cert into system trust or use `--insecure`. Verify the actual learner account's curl and Wireshark access before assigning the lab. The [instructor tests](test_tls_visibility_lab.py) exercise real verified HTTPS, fixed negotiated versions, wrong hostname and untrusted certificate handling, refusal to overwrite the public cert, and fresh trust material after restart. The [native capture workflow](../.github/workflows/tls-live-tools.yml) runs tcpdump/tshark on a disposable Linux runner. This is not a RangeOS or Security Onion deployment test. The [reviewer guide](../lessons/tls-live-visibility-reviewer.md) is withheld until submission.

The [native TLS CI run](https://github.com/cwarloe/network-analyst-development-framework/actions/runs/51523606302) passed real curl/OpenSSL, tcpdump and tshark validation. Both verified HTTPS requests returned 200; tshark observed SNI and selected version in both captures, a clear certificate in TLS 1.2, no clear certificate in TLS 1.3, and no readable HTTP. The first run identified the distinction between Wireshark's decoded content type and TLS 1.3 opaque type; the corrected native filter is in the lesson. The learner GUI, Windows and Security Onion ingest remain untested.


## Run the layered service investigation

For [Four layers, one service report](../lessons/layered-service-investigation.md), stage [layered-service-lab.py](layered-service-lab.py), [dns-failure-lab.py](dns-failure-lab.py), [dns-http-lab.py](dns-http-lab.py) and [tls-visibility-lab.py](tls-visibility-lab.py) together in an instructor-owned directory on an authorized disposable Linux learner VM. Requirements: Python 3, OpenSSL CLI, dig, curl and Wireshark with authorized loopback capture access. No privileged ports, host DNS changes, system trust changes or external traffic. The student uses a real terminal and Wireshark on the same VM; only distribute the learner lesson and public certificate, not instructor source/logs as analysis material.

Start in the instructor directory and replace the example path with an existing learner-accessible directory:

```bash
python3 layered-service-lab.py serve --cert /path/to/learner/layered-public.pem
```

In a separate instructor terminal, privately check all five real DNS/HTTPS responses:

```bash
python3 layered-service-lab.py verify --cert /path/to/learner/layered-public.pem
```

The fixture binds IPv4 loopback only, UDP 1153 and TCP 18453/18454 (one reserved but not listening). Optional `--dns-port`, `--tls-port` and `--closed-port` must be distinct high ports; tell the learner the corresponding inventory and capture filter. Stop with Ctrl+C; reset with a fresh certificate output name, reverify, and preserve prior evidence. The public certificate is fresh and short-lived, and the private key is temporary and removed on normal termination. The fixture will not overwrite an existing certificate. If a port remains unavailable after a reset, use a fresh port set rather than stopping an unrelated process. Do not modify the system trust store or use insecure TLS options.

Run `python3 -m unittest discover -s lab -p test_layered_service_lab.py -v` for real DNS/native curl regression; [native-tool CI](../.github/workflows/layered-live-tools.yml) additionally captures the actual CLI requests and checks packet evidence with tshark. Confirm the learner's certificate access and native tools before use; Windows, Wireshark GUI, remote sensor capture, Security Onion ingest and RangeOS delivery are not established by loopback testing. Hold the [reviewer guide](../lessons/layered-service-investigation-reviewer.md) until the learner's first submission.

The [first native layered-service CI run](https://github.com/cwarloe/network-analyst-development-framework/actions/runs/51533204578) passed the independent DNS/curl regression and actual tcpdump/tshark capture on Ubuntu. Native dig and curl distinguished all five cases: DNS RCODE/exit/HTTP respectively 0/0/200, 3/0/200, 0/7/000, 0/60/000 and 0/0/503 (000 is curl's no-status placeholder). Packet dissection found five DNS query/reply pairs with the expected addresses/statuses, a closed-port SYN and reset, four ClientHello SNI names, and no readable HTTP without keys. The [repository checks](https://github.com/cwarloe/network-analyst-development-framework/actions/runs/51533204602) also passed links, capture validation (Wireshark dissector/Zeek for existing datasets), narrative checks and offline inventory/provisioning tests. No learner GUI session, remote sensor ingest or new RangeOS deployment was tested.


## Shared gateway evidence investigation

[One address, several services](../lessons/shared-gateway-investigation.md) uses [shared-gateway.pcap](../assets/pcaps/shared-gateway.pcap), a new 11,800-byte Ethernet capture of 65 real packets (2026-12-24 08:07:40.411–08:07:41.127 UTC, SHA-256 `8861cb13256b20f35a0ba598eb51cf821de75af05a11ac5e9ef56e1dea4a54c5`). Native dig and curl generated real UDP DNS, HTTP and TLS 1.3 exchanges on owned loopback-only fixtures, using explicit name/address overrides and scoped certificate trust, no external requests. Only packet addresses, MACs, ports and checksums were mapped offline into documentation networks and standard ports. No TLS keys, endpoint credentials or client data are included. The DNS reply payload already contains the documented gateway address. This exercise does not assume that DNS lookup caused a subsequent connection.

The [capture and regression workflow](../.github/workflows/shared-gateway-capture.yml) regenerates a fresh capture on a disposable Linux runner and verifies both generated and committed files with [native packet and Zeek checks](check-shared-gateway.py), using Zeek 7.0.4. [The first run](https://github.com/cwarloe/network-analyst-development-framework/actions/runs/51542242919) verified five DNS pairs, four TCP initiations, two readable HTTP responses, two distinct TLS ClientHello names, no readable HTTPS status, and nine Zeek connection rows; each DNS/HTTP/SSL record correlated to its own connection via UID and full tuple. This is actual captured and parsed evidence, not verification of Elastic indexing or Hunt behavior.

To reproduce on an authorized disposable Linux lab with Python, OpenSSL, native dig/curl, tcpdump and permitted local capture (the script uses sudo only for capture if needed):

```bash
python3 lab/generate-shared-gateway.py /tmp/shared-gateway-new.pcap
python3 lab/check-shared-gateway.py /tmp/shared-gateway-new.pcap
```

The second command requires tshark and Zeek on PATH (or the recognized install path defined in the validator). The generated file has fresh timestamps, ports and TLS material; use the new capture's own import interval if assigning it instead of the committed file. No system settings need changes. For learner use, follow the [Security Onion import guide](../lessons/security-onion-groupby-primer.md) and privately preflight the actual fields, scope and UID/packet pivots described in the [reviewer companion](../lessons/shared-gateway-investigation-reviewer.md). No learner trials, live Security Onion ingestion or RangeOS deployment have been performed for this capture.


## Build the portable network application cmi5 course

The [network application native-tool workflow](../.github/workflows/rapidcmi5-transport-course.yml) builds a follow-on instructional package from four canonical lessons. It reuses the DNS course converter and the official pinned RapidCMI5 v0.28.0 player/CLI. It has a distinct stable course ID, two blocks and four AUs. It is not a replacement for the DNS course or a RangeOS scenario. No local scenario references, credentials, reviewer solutions, fixture code, quizzes, or fake SOC screens are packaged.

1. Open the successful workflow run and download the **nadf-network-application-native-cmi5** artifact. Extract the outer GitHub archive; keep the inner **nadf-network-application-native-cmi5.zip** intact. Add a new cmi5 Activity in an authorized Moodle test course and upload that inner ZIP. Do not install it as a Moodle plugin.
2. Before release, stage the environments below separately from the player, using the assigned learner account. Hand out the included PCAPs on the VM as needed; confirm that the player links also open/download correctly. For each learner, preserve initial findings, PCAP/PCAPNG and actual command/event evidence using the approved submission method; provide the associated reviewer feedback separately.
3. Test with a fresh learner registration, exercise all four launches, navigation, PCAP links, actual terminal/Wireshark/Hunt tasks, completion and submission. The cmi5 completion record is not an analytical score or evidence of task success.

| AU | Instructor lab state before launching | Hold until the first work product |
|---|---|---|
| T1.1 TCP/HTTP | [D3.1 local fixture](#run-the-dns-and-http-troubleshooting-lab), native curl, Wireshark; stage 02-conversation.pcap | [reviewer guide](../lessons/tcp-http-live-conversation-reviewer.md) |
| T1.2 TLS visibility | [Two TLS listeners](#run-the-live-tls-visibility-lab), fresh public lab-cert.pem, native curl/Wireshark; stage 04-tls.pcap | [reviewer guide](../lessons/tls-live-visibility-reviewer.md) |
| T2.1 Layered troubleshooting | [Layered fixture](#run-the-layered-service-investigation), fresh public layered-public.pem, native dig/curl/Wireshark | [reviewer guide](../lessons/layered-service-investigation-reviewer.md) |
| T2.2 Shared gateway | [Import the separate PCAP](#shared-gateway-evidence-investigation) in the assigned Security Onion lab; preflight exact import ID, time range, fields, UID pivots, Wireshark | [reviewer guide](../lessons/shared-gateway-investigation-reviewer.md) |

For local source-only development from the root:

```bash
python3 lab/build-transport-course.py build --out build/transport-course
python3 -m unittest discover -s lab -p 'test_*course.py' -v
```

Build the resulting source using the [By Light builder documentation](https://github.com/ByLightSDC/rapidcmi5/blob/v0.28.0/apps/cmi5-builder/docs/docker.md), with `--convert` and `--course-meta` referencing its course_meta.yaml. Run `python3 lab/build-transport-course.py validate path/to/package.zip` to check the actual ZIP's ID, AUs, titles, unique launch paths, three pinned capture hashes and required learner content. Packaging does not prove Moodle import, player rendering, learner tool access or indexed data; the actual test course and lab preflight remain required.


## Portable instructor kit

The [instructor kit workflow](../.github/workflows/native-instructor-kit.yml) creates **nadf-native-instructor-kit.zip**, containing the 13 canonical AUs plus standalone HTTP timing practice, 12 separate reviewer guides, five pinned captures, seven provisioning/fixture scripts, four native fixture test files and tool primers. Download the artifact and extract the inner ZIP privately. Start with [the instructor guide](instructor-kit.md). It identifies each AU's required workstation, capture or indexed import, live fixture commands and feedback boundary. Verify the manifest before staging files. The archive contains solutions: do not give it to learners or upload it as a Moodle activity. D2.2's externally sourced sample is separate.

To build from a clean repository checkout, run `python3 lab/build-instructor-kit.py --revision "$(git rev-parse HEAD)" --out build-output/nadf-native-instructor-kit.zip`. The build refuses changed capture digests or an existing output file. The archive test checks deterministic output, exact contents, hashes, source byte fidelity and rejection of a modified capture. Its CI extracts the bundle and runs the actual fixture regression tests from that directory; no external traffic, range deployment or Security Onion indexing is performed.

The [four-AU transport package build](https://github.com/cwarloe/network-analyst-development-framework/actions/runs/51550845964) passed official RapidCMI5 compilation and validated 25 slides, two blocks, all AU launch paths and three pinned captures. The [learner ZIP artifact](https://github.com/cwarloe/network-analyst-development-framework/actions/runs/51550845964/artifacts/17753424714) is separate from the instructor kit. The earlier [nine-AU DNS build](https://github.com/cwarloe/network-analyst-development-framework/actions/runs/51521389242) also passed; the subsequent build encountered a dependency-cache EEXIST error before compilation, so both workflows now use per-job npm caches.

Verified at [00ab59d](https://github.com/cwarloe/network-analyst-development-framework/commit/00ab59d857679a0abf1f776ceff76013573db733): the [instructor-kit CI](https://github.com/cwarloe/network-analyst-development-framework/actions/runs/51561872239) passed two archive tests, checked all 45 manifest entries and ran all five extracted fixture tests; the downloadable [instructor-only kit](https://github.com/cwarloe/network-analyst-development-framework/actions/runs/51561872239/artifacts/17758396949) was uploaded. [DNS native CLI/capture regression](https://github.com/cwarloe/network-analyst-development-framework/actions/runs/51561872307), [layered native CLI/capture regression](https://github.com/cwarloe/network-analyst-development-framework/actions/runs/51561872265) and [repository checks](https://github.com/cwarloe/network-analyst-development-framework/actions/runs/51561872201) passed. With isolated npm caches, both official builder jobs completed: [DNS learner package (nine AUs)](https://github.com/cwarloe/network-analyst-development-framework/actions/runs/51561872218/artifacts/17757279459) and [network application learner package (four AUs)](https://github.com/cwarloe/network-analyst-development-framework/actions/runs/51561872351/artifacts/17758595874). These are validated build artifacts, not verified Moodle imports, GUI learner trials or Security Onion ingestion. The two learner ZIPs and instructor kit have different purposes; only the inner cmi5 learner ZIPs belong in Moodle.

## Run the HTTP response timing lab

Use [the supplemental lesson](../lessons/http-response-timing.md) after the TCP/HTTP conversation activity. On an approved disposable Linux VM with Python 3, curl and learner-context Wireshark capture permission, put [http-timing-lab.py](http-timing-lab.py) in the instructor-owned directory and start it with `python3 lab/http-timing-lab.py serve` from the repo or extracted kit root. In a separate private terminal run `python3 lab/http-timing-lab.py verify`. It listens only on IPv4 loopback TCP 18081, accepts only the controlled paths, refuses an occupied address, performs bounded requests and requires no DNS/network/trust changes. Use an assigned alternate high port consistently if busy; stop only your own server with Ctrl+C. Keep its source and logs away from the learner; preserve evidence before resetting.

The new [reviewer guide](../lessons/http-response-timing-reviewer.md) explains the actual controlled delays and when to release them. The learner records actual native curl cumulative time metrics and subtracts them to locate the elapsed intervals; packet payload timestamps corroborate the observations. In local Linux testing the control completed in about 0.001s, inventory in 1.301s with the delay before first byte, receipt in 1.301s with the delay after first byte, and archive in 2.602s with both delays. These timings are run-specific, not protocol constants or scoring criteria. The [native tool workflow](../.github/workflows/layered-live-tools.yml) exercises the new fixture and captures the real commands for tshark checks. This is application-write delay, **not** a packet-loss, latency impairment or remote sensor test. Wireshark GUI, actual learner-context use, Windows and Security Onion ingestion remain unverified. The standalone lesson is in the instructor kit; the existing four-AU Moodle package and its registrations are unchanged.

Verified in [native-tool CI](https://github.com/cwarloe/network-analyst-development-framework/actions/runs/51571178359) at [941caa0](https://github.com/cwarloe/network-analyst-development-framework/commit/941caa097ae235068c97ab635cfe92e7f65f7254): all four actual curl requests returned 200. Scoped tcpdump/tshark packet timing (GET to first response, first response to final marker, seconds rounded to three decimals) was status 0.000/0.000, inventory 1.300/0.000, receipt 0.000/1.300, archive 1.300/1.300. The 0.000 values are rounded, not claims of instantaneous transmission. This independently corroborated the native client observations. [Repository checks](https://github.com/cwarloe/network-analyst-development-framework/actions/runs/51571178314) and [instructor kit CI](https://github.com/cwarloe/network-analyst-development-framework/actions/runs/51571178253) passed; the updated [50-file instructor kit](https://github.com/cwarloe/network-analyst-development-framework/actions/runs/51571178253/artifacts/17762540392) includes the supplemental lesson, private reviewer guide, fixture and tests, with all 49 manifest entries and six extracted fixture tests verified. The existing DNS and network application Moodle ZIPs are unchanged.

## Run the capture scope investigation

Reuse the [DNS/HTTP loopback fixture](#run-the-dns-and-http-troubleshooting-lab) in an authorized disposable VM. The [learner lesson](../lessons/capture-scope-investigation.md) uses two simultaneous native tcpdump recordings, native dig and curl, and Wireshark or tshark. Confirm both capture processes can use the approved interface and a fresh work directory before release. Keep the [reviewer guide](../lessons/capture-scope-investigation-reviewer.md) separate; stop the instructor fixture after the exercise. The [native CI workflow](../.github/workflows/layered-live-tools.yml) checks restricted versus broader actual packet evidence; no changes to capture permissions, network state or system configuration are required by the lesson. This supplement does not alter existing cmi5 AU IDs.

The [native-tool regression](https://github.com/cwarloe/network-analyst-development-framework/actions/runs/51687093321) passed at [da04217](https://github.com/cwarloe/network-analyst-development-framework/commit/da042176f15d9fbd8818186ce5e633caa295ed72): catalog broad DNS 0 / HTTP 200, orders DNS 0 / HTTP 503, reports DNS 3 / HTTP 200; each restricted capture retained only its assigned protocol. It used real simultaneous captures and native client traffic. The static lesson command check initially attempted to open a learner-generated file from the repository root; the runtime commands now explicitly name the locally generated capture. The native capture regression remains the verification for those commands. GUI capture permissions, actual learner use and Security Onion ingestion remain unverified.
