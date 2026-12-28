# Two ways to deliver a lesson

Every NADF lab lesson can reach a learner in two ways. Both start from the same lesson Markdown, the same captures and the same lab code, so a lesson written once works in either. Neither changes what the learner does: real Wireshark, real `dig` and `curl`, real Security Onion, and a work product they revise after feedback.

| | Path 1: RangeOS and Moodle | Path 2: HTML lessons and one lab box |
|---|---|---|
| Use it when | A RangeOS range, RapidCMI5 and a Moodle cmi5 activity are available, for example for a group or inside an approved client environment | None of those are available, or one person is building, testing or teaching alone |
| Instruction | cmi5 packages built by the RapidCMI5 workflows, uploaded to Moodle | One HTML page per lesson, opened in a browser; notes kept in the browser and downloadable |
| Lab machines | Range VMs built from the Ansible roles, one scenario per lesson stage | One Ubuntu 24.04 server, for example a Contabo Cloud VPS, set up by `lab/contabo/bootstrap.sh` |
| Setting up a lesson stage | The stage's playbook runs on the scenario's VM | `sudo nadf-lab stage <lesson> <stage>` on the box |
| Multi-machine labs | Separate VMs on the range | Containers on one private bridge on the box |
| Security Onion | A grid on the range, or a separate Import node; the lesson package carries an import playbook for it | A separate Import node ([setup](../lab/security-onion-setup.md)); `sudo nadf-lab so-import` from the box |
| Build on GitHub (Actions, Run workflow) | **D2.3 RapidCMI5 package**, **DNS native-tool RapidCMI5 course**, **Network application native-tool RapidCMI5 course**, **RangeOS import files** | **Offline HTML lessons** |
| How-to | [RangeOS import steps](../lab/rangeos/IMPORT-STEPS.md), [analyst lab](../lab/README.md#build-the-reusable-analyst-lab) | [One lab box](../lab/contabo/README.md), [start-to-finish walkthrough](../lab/contabo/WALKTHROUGH.md) |

## What both paths share

- **The lesson file.** The Moodle packages and the HTML pages come from the same `lessons/*.md`, split into slides at the same `##` headings, with the same link rules: public references stay, captures are packaged, and reviewer guides, fixture source and instructor paths stay out. [`lab/build-dns-course.py`](../lab/build-dns-course.py) holds those rules; [`lab/build-offline-lessons.py`](../lab/build-offline-lessons.py) reuses them.
- **The lab.** Both paths build the same workstation ([`nadf_analyst_base`](../lab/ansible/roles/nadf_analyst_base)) and stage lessons with the same role ([`nadf_lesson`](../lab/ansible/roles/nadf_lesson)): read-only evidence in the learner's `~/lesson`, instructor fixtures as hidden loopback services, captures recorded on the machine from fixture traffic, and the learner's `~/work` archived before every reset or stage change.
- **The lesson spec.** A lesson that needs lab state has a spec in [`lab/ansible/lessons`](../lab/ansible/lessons) naming one dataset per stage, and [`lab/ansible/datasets.yml`](../lab/ansible/datasets.yml) says what each dataset puts on the machine. The spec's `sources` lists the lesson files it serves, which is how each HTML page shows the right `nadf-lab` command on its worked, guided and independent parts. On RangeOS, each stage is one scenario on the same base image.

## For lesson authors

Write the lesson once. To make it run on both paths:

1. Keep the worked example, guided practice and independent case as `##` sections whose headings contain "Worked", "Guided" and "Independent" (or "transfer"); both builders split slides there, and the HTML page puts each stage's command on that slide.
2. Link captures as `../assets/pcaps/<file>`; both builders package them.
3. If the lesson needs a service, a staged capture, a capture recorded on the machine or a Security Onion import (`security_onion_import`, `security_onion_rules`, `security_onion_expect`), add a dataset to `lab/ansible/datasets.yml` and a spec to `lab/ansible/lessons/<lesson>.yml` with `sources: [lessons/<file>.md]`. Keep expected results in the reviewer guide, not the dataset.
4. Run `python3 -m unittest discover -s lab -p 'test_*.py'`: it builds every spec and every HTML page and checks their links.

## What changes on one box

Path 2 puts everything on one server, so some things differ from a range:

- The DNS range's three machines run as containers sharing the box's kernel on one private bridge, `nadfrange0`. The box itself is the client and the capture point on that bridge; there is no router between the machines, so a lesson that depends on hops or TTLs would look different.
- Security Onion is installed from its own ISO as a whole server, so it stays on a separate Import node.
- The learner reaches Wireshark's desktop through an SSH tunnel to a desktop that listens only on the box's loopback.
- A Windows box is possible on Contabo's Windows Server plans, but there is no `nadf-lab` for Windows; fixtures are started by hand.

## What has been checked

| | Path 1 | Path 2 |
|---|---|---|
| Lesson builds | cmi5 packages built and checked in CI (cmi5.xml at the root, captures pinned, no reviewer material) | HTML pages built and link-checked in CI |
| Lab, locally | Roles tested in disposable Ubuntu 24.04 systemd containers, 49 checks, including reboots, resets and a saved base image | Bootstrap, desktop listener and `nadf-lab` tested in a stand-in container; DNS range on one box tested on a Docker host |
| On the real platform | Not yet run on RangeOS or in Moodle | Not yet run on Contabo |
| Security Onion import code | Tested against a stand-in node with real Zeek and Suricata | The same |
| Documented, not checked | RangeOS API contract (v0.28.0 OpenAPI); Security Onion pcap import | Contabo cloud-init through its API and `cntb`; Contabo Windows Server plans; Security Onion pcap import |
| Not yet written | A Windows counterpart of `nadf_lesson` | The same |
