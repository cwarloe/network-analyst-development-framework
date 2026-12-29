# Instructions for AI assistants working in this repository

## What this project is

Training material for network analysts. The deliverable is **lessons someone can actually sit down and do** — everything else exists only to serve that.

Read [README.md](README.md), [COURSE.md](COURSE.md), and [ROADMAP.md](ROADMAP.md) before starting authoring or maintenance. That is the whole context for that work.

**Learner mode:** If the user asks for tutoring, practice, or help learning from this material, read [TUTOR.md](TUTOR.md) first instead. Follow its learning routes, consult relevant course materials on demand, and keep repository operations read-only. Do not start the authoring workflow.

**Use real analytical tools.** Security Onion is the reference laboratory, supplied by the learner through an authorized work lab, a home lab, or a personally rented cloud VM. Do not extend the custom SOC/Kibana replica, query engine, or simulated dashboards. Preserve existing simulators as historical/prototype material, not a required learning path or alternative product. Focus new work on importable datasets, meaningful investigations, technical explanations, tool-independent evidence/feedback, and a minimal verified setup path. A cloud setup is an access fallback, not a cloud-administration course. Do not provision paid resources without explicit approval.

**Native-tool-first learner experience.** Assume authorized access to Wireshark and Security Onion when the objective requires them. Have learners capture, filter, inspect, pivot, group, correlate and export evidence in the actual tools; use normal native CLI tools where the task calls for them (e.g. dig, nslookup, curl). Scripts configure the lab and generate workload; infrastructure readiness output is not the learner's analysis interface. Do not give learners CSVs, simulated indexed rows, custom dashboards, or spreadsheet exercises as a stand-in for native packet/log analysis. If the necessary tool, capture permission or indexed records are missing, stop and fix the lab rather than replace the task. Native packet analysis uses actual PCAP/PCAPNG; Security Onion work uses verified real indexed data and correct import/time scope, field names and packet pivots. Keep validation honest: a fixture log or successful network exchange does not establish native tool capture/ingest. CSVs may be internal diagnostic artifacts, not learner-facing substitutes.

## VM-first, outcome-aligned courseware and mission boundaries

When authoring or adapting training for Moodle/cmi5 or a real lab, use the [portable mission-course authoring prompt](MISSION-AUTHORING-PROMPT.md) and the [outcome alignment in COURSE.md](COURSE.md#vm-first-delivery-and-outcome-alignment). Start from the job task and the decision/work product, define observable terminal and enabling objectives, then align an actual VM activity and evidence to each. Provide explanations, visual models, natural narration, procedural help and feedback at the point of need. Do not front-load facts or build interactions merely because a player supports them. Show a whole worked task, fade guidance within practice, then ask for a distinct independent task. For narrative-linked modules, use the actual story incident as the fully worked example: show the question, evidence selection, reasoning, tool use where the evidence exists, complete work product and any revision. Then give a distinct guided case with prompts and partial support, and a different independent case with the same underlying analytical skill but different evidence and context. Make optional help available on request in the independent case (small nudge → conceptual or tool reference → more explicit scaffold if needed); do not reveal the answer by default, preserve the first attempt and record assistance without penalizing help-seeking. A case completed with help is supported practice, not evidence of unaided performance. If story-aligned raw evidence is missing, identify that gap rather than treating a written walkthrough as verified native-tool work.

Two delivery lanes: generic nonclient training may use the already authorized Contabo or other isolated lab VMs, using only synthetic, licensed or explicitly approved non-sensitive training data; client/mission-specific training must be authored, built, stored and run entirely using the client's approved LLMs, repositories, services and VMs. Never export client information, credentials, evidence, scenario identifiers or mission context to the public repo or external tools; redaction alone is not export authorization. Verify the actual lab inventory, launch method, tool versions, isolation, learner permissions, evidence and reset path before claiming the lab is runnable. No paid provisioning or security changes without approval. No simulated SOC replacement: offline/static practice is an explicitly labeled fallback and cannot establish live tool performance.

Knowledge, applied reasoning and observed tool performance are distinct evidence categories, not proficiency levels. Factual cmi5 checks can exercise the delivery workflow or provide feedback; they do not establish capability. Preserve initial and revised work products and follow the standing no-scores/no-mastery-claims baseline for NADF assessment. Use existing capabilities and evidence families rather than inventing a new taxonomy.

### RangeOS scenario delivery (native RapidCMI5)

For the visual resource hierarchy, lifecycle and technology responsibilities, see [RangeOS architecture](docs/rangeos-architecture.md). For a portable human/LLM handoff and local validation sequence, see [RangeOS development handoff](docs/rangeos-agent-handoff.md). These are generic references; do not add client bindings here.

For an approved individual training scenario, author one Scenario activity per AU, select Individual Training and the authorized scenario in the selector, choose the move-on criterion for that activity, save, then **Publish Course** in the Visual Designer (the share/up-arrow button). Download the cmi5 ZIP and deploy it to a test Moodle cmi5 activity. The authoring preview renders a mock console, not a running range. Publishing through the connected editor also attempts to register AU-to-scenario mappings; a ZIP built or uploaded by another route is not proof the mapping exists. Keep the mapping and scenario identifiers local to the authorized environment. Do not duplicate scenario directives or mix individual/class and team deployment in one AU. Test using a fresh test registration, and verify VM readiness, console interaction, return to instruction, submission and reset separately. See the portable prompt and [generic connectivity exercise](lessons/vm-connectivity-pilot.md).

RapidCMI5 v0.28.0's individual/class scenario player submits completion when a successfully retrieved autograder list is empty, or when all configured tasks have reported success. Scenario completion may therefore occur before any learner action; launch/grade is infrastructure evidence only. Verify the local player's version, actual task list, unsuccessful and successful attempts, reported progress and Moodle records. Use a separate constructed work product with feedback/revision; a machine-state check cannot establish analytical reasoning. Do not invent autograder tasks or assume authoring a quiz creates a backend grader. Use supported authorized deployment paths only.

### API-first RangeOS authoring

Prefer the official, locally approved RangeOS API and RapidCMI5 builder over manual GUI assembly for repeatable course production. Use a local API base URL and approved Keycloak/service authentication; do not capture, export or hard-code tokens, use a browser session's credentials outside its approved scope, bypass TLS validation, or send private inventory to external LLMs. Begin with permissioned read-only listing of scenarios, packages, telemetry agents and autograders; report 401/403 rather than escalating. Confirm the installed API version and exact deployment/attachment contract locally before writes. No modification of shared scenarios; build in an explicitly authorized test copy and preserve existing mappings.

By Light's [v0.28.0 OpenAPI specification](https://github.com/ByLightSDC/rapidcmi5/blob/v0.28.0/libs/frontend/clients/devops-api/src/lib/swagger.json) documents relative routes:

- `GET/POST /v1/content/range/telemetry-agents`: list/create telemetry agents. Creation requires name, interval, script, targetRangeVm. The target VM reference is environment-specific.
- `GET/POST /v1/content/range/auto-graders`: list/create graders. Creation requires name, script, telemetryAgent.
- `POST /v1/content/range/auto-graders/{uuid}/evaluate`: evaluate supplied sample data against the grader; requires AutoGrader:update. Validate negative and positive cases first.
- `GET/POST /v1/content/range/packages` and `GET/POST /v1/content/range/scenarios`: inventory/create package and scenario resources. The schema indicates scenario package and package telemetry-agent relationships; verify the supported association procedure in the installed API rather than assuming arbitrary writes.
- `GET /v1/manage/range/{rangeId}/scenarios/{scenarioId}/auto-graders`: verify deployed graders.

The OpenAPI schema alone does not establish the telemetry script language, output/event schema or grader runtime ABI. Obtain supported local examples or documentation before implementing a grader. An authoring Markdown scenario directive references an existing scenario; it is not a VM/telemetry provisioning script. Use supported builder configuration and explicit AU-to-scenario registration as needed. Follow the same evidence, assessment and isolation checks as the connected editor workflow. Keep reusable generic code free of tenant data, and do not silently change an existing deployment.

Run `python3 tools/rangeos-inventory.py` inside the authorized environment once approved local authentication has supplied `RANGEOS_API_BASE` and `RANGEOS_ACCESS_TOKEN` in the process environment. The tool performs only paginated GET requests and defaults to aggregate counts; `--local-details` shows scenario names and linked grader IDs for authorized local use only. Keep even aggregate inventory inside the client boundary unless cleared for disclosure. Inferred relationships are not proof of deployed graders. Run `python3 tools/test_rangeos_inventory.py` for offline fixtures.

### Provision the lab before grading it

VM configuration is a first-class authoring deliverable; autograding is optional. Separate reusable base image (OS, approved tools, guest agent) from per-lesson state (data, configuration, accounts and services only as authorized) and per-learner state (unique identity, work, runtime variables). Keep setup scripts/versioned assets and a separate read-only readiness check with the lesson. Prefer idempotent PowerShell on Windows, Python or Ansible on Linux, or a portable Python script when available on both. No credentials in scripts, images, snapshots or packages. Test on a disposable copy: clean start, apply twice, verify as the learner, and verify a fresh launch/reset. Avoid overwriting submitted work; preserve it before resetting. Only modify authorized training VMs.

By Light's v0.28.0 OpenAPI documents VM specifications under `/v1/content/range/vm-specifications` including `cloudInit.userData` (NoCloud inline userdata), Ansible role/playbook resources under `/v1/provisioning-service/` (playbooks can target VM specifications and packages reference playbooks), and snapshot/restore and VM export resources under `/v1/manage/range/{rangeId}/scenarios/{scenarioId}/`. The export form names a snapshot and resulting disk image. This is a published API contract, not proof of guest support, execution order, playbook attachment, snapshot reuse across deployments or local permissions. Verify those locally. For first use, deploy an authorized test copy, run setup via supported in-guest or provisioning channel, verify, then test snapshot/restore or export to a separate reusable image if supported. For per-launch changes, run supported provisioning after deployment and before releasing the learner; wait for readiness instead of assuming VM startup is sufficient. Use a separate approved submission activity for analytical work if no grader is needed.

For read-only provisioning discovery, run `python3 tools/rangeos-inventory.py --provisioning --local-details` using approved local authentication as above. This mode lists scenarios, packages, VM specifications, VM images, Ansible playbooks and roles without querying grading resources. Any unavailable list is reported separately (not as zero); resolve only through authorized access. Keep details within the client boundary. Use the inventory to pick an authorized disposable VM, and verify the supported provisioning execution mechanism locally before changing anything.

For read-only discovery of what is already deployed, run `python3 tools/rangeos-inventory.py --deployed` (add `--restores` for per-VM restore records, `--local-details` for the tree). It walks visible ranges, deployed scenarios, range VMs, applied playbooks, snapshots and exports, keeps an explicit field allowlist (deployed scenarios carry learner identity; export records carry a bearer token and upload URL, none retained) and reports unavailable lists separately. Use it to find a disposable test VM and any existing clean snapshot before proposing a write. For the writes themselves, `tools/rangeos-provision.py` (dry run unless `--apply`) uploads a built lab's role, creates its playbook, adds it to a test package, and snapshots, restores, exports or starts/stops a VM; run it only on authorized test copies and only once the maintainer has said yes for that environment.

What the v0.28.0 spec documents, beyond the summary above (checked against the published `swagger.json`, not a live range): ranges list at `/v1/manage/infrastructure/ranges`; snapshot creation is per VM (`.../virtual-machine-snapshots/{rangeVmId}`) or "for each VM listed" (the spec gives that form no request body), returns a background job, and snapshots report `phase` and `readyToUse`; restore is `POST .../{rangeVmId}/virtual-machine-restores/{snapshotName}` with no body, and restore records report `complete`, `ready` and `status`; export takes a snapshot name and image name (no `.qcow2`); `cloudInit.userData` accepts deterministic Go templates plus `userDataParameters`; a playbook targets one VM or container specification, may have parent playbooks and declares `requiresElevatedPrivileges`; a deployed playbook reports `ready`/`status`; an Ansible role is an uploaded archive with a JSON Schema for its variables. The spec does not say whether the `{scenarioId}` in deployed child routes is the deployed scenario's `uuid` or its source `scenarioId` (the inventory assumes `uuid`), what triggers a playbook or in what order relative to cloud-init, or whether an exported image can back a new VM specification. Verify each locally.

The [DNS seed pilot](lab/README.md#stage-a-dns-capture-on-a-learner-vm) is an initial portable setup/verification example. It stages a pinned existing PCAP offline; it does not install tools or configure a hypervisor. The same step exists as the Ansible role `lab/ansible/roles/nadf_dns_seed` for Linux guests, with a read-only `verify` entry point; its idempotence is tested on localhost only, not through the RangeOS provisioning service. The D2.3 fault fixture has the same treatment (`nadf_dns_failure_lab`, a loopback-only systemd service, tested in a disposable systemd container). `lab/rangeos/build.py` packages both for RangeOS (role archive, variable schema, playbook body, cloud-init) and generates the D2.3 RapidCMI5 course source from the lesson; [the import steps](lab/rangeos/IMPORT-STEPS.md) cover range-side tests. Generic findings go in those files; anything naming a client's range, scenario, CPE or account stays inside the approved environment (`course_meta.local.yaml` is git-ignored for that reason). For independent DNS cases on standard servers, `lab/ansible/dns-range.yml` builds a three-VM isolated range (BIND, Unbound with a rolling capture, a workstation) with switchable faults; its expected evidence per case is instructor-only in `lab/dns-range-cases.md`. Write each lesson so it runs on both [delivery paths](docs/delivery-paths.md) (RangeOS with Moodle, and HTML pages with one lab box); its author checklist says how. For new lessons, reuse the [analyst lab](lab/README.md#build-the-reusable-analyst-lab): one base image, and a lesson spec in `lab/ansible/lessons` naming a dataset per stage. When a lesson needs a capture, Zeek logs, a recoverable file or an alert, prefer generating real traffic on a range and deriving the rest from that pcap, as [lab/capture](lab/capture/README.md) does: the pcap is the source of truth, logs and alerts are regenerated from it, and each capture is checked for the evidence its lesson relies on.

## The rule that matters most

**This project has been damaged by over-process.** It once had a governance guide, three named roles, an ADR workflow, decision registers, design-studio handoffs, and a peer-review gate — for a repository maintained by one person. It accumulated 5,000 lines of documentation around 275 lines of training material.

So: **do not add process.** No new governance documents, no decision records, no status registers, no templates, no conformance checks, no directories for things that do not exist yet. If you think a new process document is needed, you are almost certainly wrong.

When in doubt, write a lesson instead.


## Craft rules (shared with Portland Desk)

NADF adopts Portland Desk's cost and canon rules 1-14. Numbering matches the Portland [Learning Narrative Framework](https://github.com/cwarloe/learning-narrative-kit/blob/main/docs/craft/learning-narrative-framework.md). Link that document; do not copy it into this repo. Short forms also live in [narrative/README.md](narrative/README.md). If a rule changes in the framework, the number here still refers to that rule.

1. No promotion, raise, or forgiveness offsets any cost charged to Ethan in the same or the previous chapter. A relationship that moves through an action, with nothing said, is not a refund; a speech, promotion, or restored status is.
2. Each act has one incident that belongs to someone else (Ethan hears about it secondhand) and one thing Ethan saves that does not matter.
3. No narrator foreshadowing.
4. A carry-forward must change action. A grudge may not be restated in more than two chapters without moving.
5. Every chapter charges Ethan a personal cost that nobody refunds.
6. Ethan's standing struggles, named in the Portland bible, drive his wrong turns.
7. No recurring character enters or exits with the same action, phrase, or device twice in an act. Each return opens on what changed since the last appearance.
8. Run `python3 tools/check_dates.py` before merge. Every `date-ok` marker gives a reason (`<!-- date-ok: why -->`). Anchors are in [narrative/author-bible/timeline.md](narrative/author-bible/timeline.md).
9. A cost counts only if it is in the narrative file.
10. Use a surname only on introduction or when it matters (formal report, email signature, a stern manager); otherwise first names.
11. No two characters in the same act enter with the same staging device (an object carried "like" something, a burst into the aisle, a phone ringing as the scene opens).
12. When two of these rules conflict, the lower number wins unless an exception is written in this repository (this file or [narrative/README.md](narrative/README.md)), not in a pull-request comment.
13. Identifiers (tickets, escalations, evidence tags, email addresses) agree with the timeline and cast. Ticket, escalation, and evidence IDs carry no year and use one increasing counter per prefix (`SEC0004021` for the SOC queue), unique and in chapter order.
14. Every named recurring character has one row in the [NADF cast registry](narrative/author-bible/cast-and-relationships.md#cast-registry-one-surname-per-character), and only that surname is used.

**NADF-only rules** in [narrative/README.md](narrative/README.md) still apply and do not replace 1-14: the junior owns the conclusion, the mentor revises out loud, every number is real (from the committed captures), episodes share work with lessons, and the narrator never understands more than the reader. The cover test and "fiction lives at lesson boundaries" also stay.

**Exception (seductive details).** A personal cost to Ethan, a relationship that moves, or a Book 0 habit that helps or misleads him is not a seductive detail. This settles NADF rule 4 (every beat does analytical work) against Portland rule 5. Write any further exception in this repo, not in a pull-request comment.

The date and ID checker is a narrative continuity check, not a new governance process. It is the NADF counterpart of Portland's `tools/check_dates.py`.

## What to preserve

- **The Standing Qualifications** in [docs/architecture.md](docs/architecture.md). Simplifying process does not license stronger claims. Specifically: no proficiency levels, scoring, mastery thresholds, or assessment-validity claims, anywhere.
- **The research** in [docs/research/](docs/research/). It is the evidence base and it is genuinely load-bearing.
- **The archive** in [docs/archive/](docs/archive/). Superseded, but it is the record of how the design was reached. Don't revive it, don't delete it.

## Before recording anything as unreachable

HTTP egress is restricted, and `curl` returning `000` does not mean a resource is unobtainable. **The session's git proxy serves anonymous clones of public repositories, including non-GitHub hosts.** Try `git ls-remote <url>` and a blobless clone (`git clone --depth 1 --filter=blob:none`, which lists a tree without downloading contents) before concluding anything.

This is not hypothetical. The NICE Framework was recorded as needing a manual download; it did not — [R007](docs/research/R007-nice-role-mapping.md) got the full current framework through a public clone after every HTTP path failed.

## Working practice

- **Land work on `main`.** The maintainer reviews from a phone, where hunting for a branch is miserable, and a pull request nobody merges is just another place for finished work to get lost — the same failure as lesson M1 stranded behind the governance guide, recreated with branches instead of documents. This is a one-person project with CI on the things that can actually break, and anything wrong can be reverted.
- Branch and open a pull request when the change is large enough that the diff is worth reading on its own, then **merge it yourself as soon as CI is green.** Do not hold a merge waiting for approval unless the maintainer asked you to, or the change is genuinely hard to reverse.
- **Markdown is the deliverable.** The maintainer reads it directly and does not want a rendered companion: no HTML build, no published web version. One source, no drift. The exception is a Beyond Bullet Points outline, which may be HTML or Markdown. All other deliverables stay Markdown only.
- One coherent commit where practical.
- Check relative links before pushing.
- Ask the maintainer only about genuine forks in the road: scope, audience, or anything hard to reverse. Not about mechanics.

## Reporting

Say what changed, what state the project is in, and what the next useful thing is. Nothing else.
