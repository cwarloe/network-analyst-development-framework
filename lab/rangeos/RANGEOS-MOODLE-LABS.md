# RangeOS + Moodle: delivering real-VM training labs

A practical companion to [Import NADF labs into a RangeOS range](IMPORT-STEPS.md). This guide explains how to connect a runnable lab to the learning experience. It is not an installation-specific API contract or a claim that every lab has been commissioned.

## Architecture and terms

| Layer | What it owns |
|---|---|
| NADF lesson source | Objectives, explanation, practice, evidence requirements, solution |
| RapidCMI5 / cmi5 | Authoring and packaging; assignable units (AUs), launch and learning records |
| Moodle / mod_cmi5 | Course, enrollment, cmi5 activity, completion and instructor assessment |
| RangeOS integration | Environment selection and AU-to-scenario association |
| RangeOS scenario definition | Packages, VM specifications, networks, consoles, configuration |
| Deployed scenario | Runtime instances and learner access; independently commissioned and reset |

An AU activity identifier is not the Moodle course-module ID, scenario UUID, deployed instance ID, or launch URL. The identifier may be URL-shaped without being a browsable site. Do not use a session URL as an identifier.

## Recommended authoring workflow

1. Define a measurable performance outcome. Author a worked example, guided practice, independent practice and separate instructor solution. Specify actual evidence from Wireshark, Security Onion, native tools, firewall logs or other relevant tools.
2. Design the minimum isolated topology supporting the task. Use approved installed images, local address allocations and learner access groups. Include a target or service when validating traffic across a firewall; a management workstation alone cannot prove forwarding policy.
3. Create a disposable scenario in Scenario Designer or adapt an authorized exported design. Confirm package, image, VM, network and console references. Distinguish saving a design, publishing components, validating, and deploying. Do not assume that an exported plan is self-contained or that importing it remaps resource IDs.
4. Commission each guest: verify actual NIC mapping, routes, isolation, console/login, tool availability and expected baseline traffic. GUI-assigned network settings do not prove guest networking. For configuration, use supported cloud-init images or reusable Ansible roles/playbooks; the latter need appropriate OS compatibility and guest access. Extra disks and control NICs are optional design decisions, not prerequisites for all VMs.
5. Verify the baseline with both positive and negative controls as applicable. Capture clean state or use repeatable provisioning, then verify an independent learner launch and reset. Keep training data within the isolated lab.
6. Build the cmi5 package using the approved builder/editor; import the **published cmi5 ZIP**, not the source ZIP or RangeOS plan, into a Moodle cmi5 Activity. Test the learning content first.
7. Configure the appropriate RangeOS environment and map the relevant AU to the published scenario through the integration. RapidCMI5 can offer a Create AU Mappings publish option; check availability and exact behavior in the installed version. A scenario slide in content alone is not proof that the mapping exists. For manually entered mappings, obtain the exact AU identifier from the package's cmi5.xml or the decoded activityId parameter in an actual cmi5 launch. Treat other launch parameters (especially fetch, token, actor and registration) as sensitive. Confirm scenario type, duration, and move-on criteria against the installed UI.
8. Test as a learner: launch from Moodle, open the intended VM consoles, perform the task, submit evidence, return/exit, verify recorded status and reset. If mapping is unavailable, a separately managed scenario and cmi5 lesson can be a useful pilot, but it is not a verified integrated launch.

## Provisioning patterns

| Pattern | Good fit | Verify before use |
|---|---|---|
| Seed capture on a learner VM | Introductory Wireshark practice | Capture integrity, readable path, tool installed |
| Loopback fixture with system service | Repeatable DNS/HTTP diagnosis | Service readiness, correct responses, learner permissions, restart/reset |
| Multiple VMs on an isolated network | Routing, DNS resolution, firewall or SOC tasks | Guest IPs/routes, service availability, positive and negative controls, capture/log evidence |
| Approved Ansible role or cloud-init | Repeated guest configuration | Version and image support, execution ordering, idempotence, failure visibility |
| Snapshot or exported image | Fast clean start after commissioning | Supported lifecycle; fresh deployment and restore actually work |

See [IMPORT-STEPS.md](IMPORT-STEPS.md) for NADF build artifacts, local verification commands, and API-contract caveats. Its local fixture tests do not establish live RangeOS compatibility. Prefer the GUI and offline review if live API access is not authorized.

## Evidence and completion

- **Launch** means the learner opened the activity, not that they can perform the task.
- **Completed** can represent learner attestation or completion of defined steps. **Passed** should be emitted only when an implemented, validated assessment determines a pass. Match the package moveOn and integration criteria; do not require a pass that the AU never emits.
- A missing autograder does not prevent a lab from being useful. Add a Moodle Assignment for screenshots, packet/log evidence and a short explanation; use an instructor rubric and keep solutions separate.
- If infrastructure fails, mark the attempt blocked and allow retry instead of failing the learner.
- Re-run the lab as a fresh learner to detect leaked state, inaccessible consoles and completion-on-launch problems.

## Troubleshooting by layer

| Symptom | First check |
|---|---|
| Scenario queued | Job status and dependencies; queued is not ready. Do not repeatedly submit. |
| Console unavailable | Scenario group/ACL, console association and deployed VM health before guest credentials |
| Guest cannot reach target | Actual NIC order, IP/route, listening service, firewall rule/log and isolation |
| AU mapping rejected | Exact AU identifier, scenario and environment, required fields, duration minimum in installed UI |
| Activity opens but no environment | Mapping exists, default environment, learner enrollment/access; inspect sanitized launch evidence |
| Completion on launch | Verify statements/criteria and use independent performance evidence |
| Editor or mapping menu missing | Effective Moodle capability and context; compare supported SSO role mapping with a known-good authorized author |

Keep installation-specific role mapping, secrets, internal identifiers, raw exports and learner data in the organization's approved workspace. Do not widen access or bypass identity controls. Verify installed plugin versions and current documentation before executing API or infrastructure changes.

## Development status and next milestone

NADF DNS lab fixtures have documented local verification, and cmi5 packages can be produced independently of deployment. Live end-to-end acceptance is a separate milestone: a commissioned disposable scenario, successful mapped AU launch, verified student task, evidence submission, and clean second learner run. Record each as observed, documented, proposed or pending; never conflate them.

## References

- [NADF RangeOS import and provisioning guide](IMPORT-STEPS.md)
- [Lesson build guide: launch chain, failures and checklist](../../docs/rangeos-moodle-lesson-build-guide.md), the [LLM build prompt](../../docs/llm-lesson-build-prompt.md) and [`tools/check-cmi5-package.py`](../../tools/check-cmi5-package.py)
- [By Light Moodle RangeOS integration](https://github.com/ByLightSDC/moodle-mod_rangeos)
- [By Light RapidCMI5](https://github.com/ByLightSDC/rapidcmi5)
- [cmi5 specification](https://github.com/AICC/CMI-5_Spec_Current)
