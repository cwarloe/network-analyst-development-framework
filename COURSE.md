# The Course — Foundations of Network Analysis

> **Book 1 direction:** These nine written lessons are now the technical source material for a proposed 14-episode first book, **[Learning to See](BOOK-1.md)**. They remain the current runnable course until replacement episodes have technically validated exercises. The [existing-material map](BOOK-1.md#existing-material-map) records what is reused, split, extended, or newly built.

Nine lessons. **All are written** — [01](lessons/01-what-the-analyst-is-for.md), [02](lessons/02-reading-a-conversation.md), [03](lessons/03-names-and-expectations.md), [04](lessons/04-what-encryption-hides.md), [05](lessons/05-vantage-point-and-evidence.md), [06](lessons/06-application-investigation.md), [07](lessons/07-outbound-investigation.md), [08](lessons/08-judgment-and-handoff.md), and the [09 capstone](lessons/09-capstone-encrypted-outbound-traffic/README.md).

The course develops an analyst who can look at network activity, explain what is happening and why it matters, and produce a defensible assessment that another person can act on.

Design references: [architecture](docs/architecture.md), [capability model](docs/capability-model.md), [evidence model](docs/evidence-model.md).

## VM-first delivery and outcome alignment

This is a proposed delivery design for the existing course and its DNS cmi5 pilot, not a replacement course, tested task standard or new proficiency scale. Start with the operational outcome and work product, then work backwards to the moments when support is needed. The [capability model](docs/capability-model.md) and [evidence model](docs/evidence-model.md) remain the design references. Lessons reach learners through RangeOS with Moodle or through HTML pages and one lab box, built from the same lesson files; see [Two ways to deliver a lesson](docs/delivery-paths.md).

**Terminal outcome:** Given an unfamiliar bounded operational question, authorized lab VMs and telemetry, appropriate role access, and the evidence available at the time, investigate network behavior and communicate a defensible, actionable, revisable assessment to the relevant decision owner. Produce a traceable evidence annex, describe expected and observed behavior, distinguish observations from inference, consider credible alternatives, state evidence gaps and recommend a proportionate next action. Preserve the first and revised work after feedback. Mission-specific outcomes and acceptable work characteristics require local SME confirmation.

| Enabling objective | Learner performance in a real environment | Observable evidence | Point-of-need support |
|---|---|---|---|
| Explain communication purpose and expected behavior (OC-1–4) | Observe a normal exchange in an authorized lab; model the systems and protocol relationship | Annotated causal diagram, prediction and packet/log evidence | Short mechanism explainer before interpreting an unfamiliar exchange |
| Locate and qualify evidence (OE-1–5) | Sign into the assigned analyzer VM, set an import/time scope, inspect relevant events, pivot to packets as necessary | Exact queries, scope, recorded sources/fields and limitations | First-use tool walkthrough; optional field primer when stuck |
| Investigate alternative explanations (IR-1–6) | Compare expected behavior with a controlled failure or unusual pattern; test a discriminating prediction | Initial hypotheses, checks and revised explanation | Worked reasoning model followed by faded guidance, not a universal checklist |
| Make a proportionate judgment (JU-1–4) | Evaluate evidence and decide whether to gather more, defer or hand off | Bounded conclusion, confidence basis, next evidence or stopping point | Contrast cases and mentor feedback after a first attempt |
| Communicate and revise (CT-1–4, LR-1–4) | Deliver a technical handoff, receive feedback, revisit on a different case or later evidence | Original and revised artifact, evidence references, assistance and transfer record | Just-in-time handoff reference; feedback after submission; delayed related case |

### DNS pilot: objectives before content

Treat the current D1/D2/D3 cmi5 packages as delivery prototypes; a Moodle launch or score is not a learner trial or capability measurement. The following is the target real-tool sequence, to be validated in an authorized lab.

| Slice | Objective | VM work and resulting evidence |
|---|---|---|
| [D1.1 — A name resolved](lessons/dns-resolution-vs-connection.md) | Explain the difference between name resolution and reaching a service | Observe a controlled normal lookup on a learner workstation and inspect its evidence in Wireshark; predict the separate connection evidence, without claiming it happened |
| [D1.2 — Match the exchange](lessons/dns-pair-exchange.md) | Pair the DNS request and reply and calculate elapsed time | Use Wireshark or authorized packet tool to locate matching frames, record tuple, question, ID, timestamps and result |
| [D1.3 — Names, aliases and addresses](lessons/dns-alias-addresses.md) | Trace aliases and candidate addresses | Inspect actual answer records in packets; explain what a DNS answer can and cannot establish about subsequent traffic |
| [D2.1 — When DNS answers change](lessons/dns-answer-variation.md) | Distinguish plausible answer variation from an unsupported assumption of cache behavior | Compare repeated observed replies, TTLs and returned addresses; specify what resolver evidence would discriminate caching explanations |
| [D2.2 — First Hunt](lessons/dns-first-hunt.md) | Independently scope and pivot indexed DNS evidence | Launch the assigned Security Onion VM, use Hunt to find a known import, group, expand and correlate a different event; record actual field names and UID where available |
| [D2.3 — What actually failed?](lessons/dns-failure-lab.md) | Differentiate DNS failure patterns | Generate real UDP DNS traffic in a controlled local fixture; compare NXDOMAIN, NOERROR with no relevant data, SERVFAIL and no observed reply; verify a control and propose the next check |
| [D3.1 — Where did the request fail?](lessons/dns-http-troubleshooting.md) | Test a troubleshooting hypothesis | Compare real DNS and HTTP observations in a controlled local lab, request new evidence, revise and hand off; follow with distinct multi-VM/Hunt practice when validated |
| [D3.2 — Same count, different behavior](lessons/dns-timing-patterns.md) | Evaluate an unusual DNS pattern in context | Capture two bounded live DNS observation windows in Wireshark, filter and quantify packet timing and counts, compare plausible explanations and request discriminating evidence; extend to unfamiliar indexed observations when validated |
| [D3.3 — DNS investigation: is the pattern enough?](lessons/dns-independent-investigation.md) | Independently deliver a reproducible DNS incident assessment | Use Security Onion Hunt on an individually imported unfamiliar capture and Wireshark packet evidence; cite actual scope, fields and decisive observations, submit and revise an evidence-bounded handoff |

The desired cadence is a short explanation only when necessary, then a real tool task: complete worked demonstration, guided completion, independent transfer. Optional ATF help targets specific gaps rather than gating the whole course. Match a narrative-linked worked example to the story and reserve a different case for transfer. Static tables and simulated traces may support practice but are not evidence of live tool use. The exact learner VM launch links, scenario IDs, permissions, data, fields and reset path are environment-specific; verify them before release.

**Follow-on transport and application practice:** After DNS, the [live TCP/HTTP conversation lab](lessons/tcp-http-live-conversation.md) reuses the D3.1 fixture to examine actual TCP establishment, HTTP request/response and termination in Wireshark, then pivots to the existing Lesson 02 capture. It bridges from name resolution to transport and application evidence without requiring a new VM image or range deployment.

**Encrypted transport continuation:** [Live TLS visibility](lessons/tls-live-visibility.md) uses two real HTTPS listeners, a short-lived lab certificate and native curl with explicit scoped trust. Learners compare packet and endpoint evidence and troubleshoot a hostname mismatch; an existing capture supports later practice. No system trust or network settings need changing.

**Layered transfer:** [Four layers, one service report](lessons/layered-service-investigation.md) integrates DNS, TCP, TLS and HTTP with five real local service checks: a control, guided investigation and three independently investigated tickets. The work product is a traceable fault-domain handoff and revision, not a quiz or readiness score. The [fixture](lab/README.md#run-the-layered-service-investigation) does not establish Security Onion ingestion or remote sensor visibility.

**Indexed cross-layer transfer:** [One address, several services](lessons/shared-gateway-investigation.md) uses a distinct, real lab-generated PCAP. The learner joins actual protocol records to same-flow connection UIDs, distinguishes DNS-to-connection associations from UID joins, and hands off an evidence-bounded decision about shared-gateway application success. Native packet and Zeek checks passed; local Hunt ingestion still requires preflight.

**Portable network application delivery:** the four follow-on lessons above form two blocks (Transport and visibility; Cross-layer investigation) in a distinct [RapidCMI5 course](.github/workflows/rapidcmi5-transport-course.yml). It embeds only canonical learner instruction and three validated PCAPs, with external learner-VM work and separately held reviewer feedback. See [build and staging](lab/README.md#build-the-portable-network-application-cmi5-course); completion is not evidence of tool performance.

**Supplemental transport timing:** [HTTP response timing](lessons/http-response-timing.md) adds a live control, guided contrast, independent ticket and delayed separate transfer case. Native curl and packet timestamps expose which phase is long without equating observed delay with root cause. This is a standalone extension to the existing transport course, not a new AU or actual network impairment.

**Story-linked competing explanations:** [More than one explanation](lessons/competing-explanations-lab.md) works the existing WS-10 story against its committed PCAP, then fades help across two distinct real local HTTP captures. The skill is evidence selection and revision of competing explanations, not identification of attack signatures. Separate reviewer follow-up is held until the initial work is saved.

**Story-linked analyst judgment:** [What can you responsibly say?](lessons/calibrated-handoff-lab.md) extends Lesson 08 and Book 1 Episode 13 with live TCP/HTTP evidence, two-audience handoffs, later evidence and a distinct independent case. It is a standalone native-tool practice, not a new AU or scored assessment.

**Supplemental capture scope:** [Evidence scope](lessons/capture-scope-investigation.md) turns the Lesson 05 evidence-planning concept into actual native capture and packet inspection. The learner compares two recordings of the same bounded DNS/HTTP workload and delivers a revised, scope-qualified handoff. It reuses the existing fixture and remains separate from the packaged AUs.

**Delivery lanes:** generic nonclient courseware uses approved existing Contabo or other isolated VMs (the original Security Onion setup is documented; current availability must be checked). Restricted client/mission content stays within the client's approved authoring and execution boundary, including LLM, build runner, media, data, lab and repository. Use the [portable authoring prompt](MISSION-AUTHORING-PROMPT.md) to start that work internally. Keep all sensitive context out of public NADF and generic VMs. No new VM purchases or changes to existing security configuration without approval.

A supplementary [VM connectivity pilot](lessons/vm-connectivity-pilot.md) offers a read-only, two-console task for testing the delivery and evidence workflow before connecting the DNS lessons to a real lab. Native scenario delivery and autograder checks are described in [AGENTS.md](AGENTS.md#rangeos-scenario-delivery-native-rapidcmi5). Neither the pilot nor an automated completion is a validated learner trial.

## Entry assumptions

The **primary learner** has several years of general IT experience and broad but uneven networking or cybersecurity knowledge acquired through certification study, self-study, workplace exposure, or some combination. This is their first dedicated network-analysis role. No prior network-analysis experience or familiarity with Wireshark, `tshark`, Zeek, Security Onion, Hunt, or Kibana is assumed.

[`lessons/self-check.md`](lessons/self-check.md) is the optional, learner-facing side of this: seven prompts that ask a reader to *produce* an explanation rather than recognise a term, because recall and a working model feel identical from the inside. It gates nothing and scores nothing.

That profile sets the course's pace; it is not an admission requirement. A computer-confident learner with less IT or networking experience remains inside NADF's **accessibility envelope**, but may need optional, just-in-time support for particular vocabulary, technical models, representations, or tools. Such support should repair a specific gap without supplying the analytical reasoning or conclusion a lesson is designed to develop. See [what the lessons currently assume](docs/assumed-knowledge.md).

## Work in Security Onion

Use your authorized Import lab for indexed exercises. [First Hunt](lessons/dns-first-hunt.md) walks through a DNS import. [Working an import](lessons/security-onion-groupby-primer.md) covers scope, grouping and pivots. Save your first handoff for [Investigation 06](lessons/06-application-investigation.md) or [Investigation 07](lessons/07-outbound-investigation.md) before reading its worked debrief. The written cases supply their own evidence.

## Book 1 episode material

One Book 1 episode has technical material built. It is runnable now and does not replace any lesson.

| Episode | Follows | Technical material | Reuses |
|---|---|---|---|
| 3 — Before You Look | [`narrative/02-before-you-look.md`](narrative/02-before-you-look.md), after lesson 02 | [`lessons/e03-before-you-look/`](lessons/e03-before-you-look/README.md) — prediction and visible revision, IR-3, LR-1, LR-2 | New capture; no lesson content replaced |

## Design commitments

These follow from the baseline and constrain the outline. They are the reason the lesson order looks the way it does.

- **Reasoning is threaded, not bolted on.** Baseline principle 3 rules out a standalone "analytical method" lesson. Each lesson develops analytical capability *through* its technical subject matter.
- **Expected behavior precedes anomaly.** Baseline principle 4. Normal DNS, normal TLS, and normal failure come before beaconing, tunneling, and exfiltration. An analyst who cannot describe healthy traffic cannot justify calling anything unhealthy.
- **Troubleshooting precedes threat.** A misread firewall change and a covert channel look alike to someone who has only been taught to look for covert channels. Lesson 06 exists to make lesson 07 honest.
- **Guidance fades, inside each lesson as well as across them.** Baseline principle 5. Across the course, 01–04 are worked examples and guided practice, 05–07 move to guided-independent, and 08–09 are independent. Within each lesson the same ramp repeats in three rungs: a **worked example** shown in full, a **guided practice** rung with prompts and no answer key, then the **work product** unaided. [R005](docs/research/R005-instructional-design-review.md) flagged that fading only at lesson boundaries leaves the right fade point undetectable, since it differs by audience; the middle rung is where a learner finds out where they actually are.
- **The middle rung holds deep structure constant and varies surface.** The guided rung rehearses the same move as the worked example on deliberately unlike material — lesson 01 goes from an exfiltration alert to a slow intranet, lesson 05 from a data-egress question to a deny-only firewall log. Same-surface practice teaches learners to match phrasing rather than recognize the pattern. Where a lesson runs on a capture and there is no second case in the data, the rung asks a different question of the same data — predict before you look, or say what the log alone cannot establish.
- **Every lesson ends in a work product,** not a quiz. Capability is integrated performance, so the lesson's output is the evidence.

## The nine lessons

Capability IDs reference the [capability model](docs/capability-model.md). Evidence families (EF) reference the [evidence model](docs/evidence-model.md).

| # | Lesson | Technical spine | Analytical development | Capability IDs | Work product | EF |
|---|---|---|---|---|---|---|
| 01 | [What the analyst is for](lessons/01-what-the-analyst-is-for.md) | The decision an analyst serves; where analysis sits in a cyber defense team | Separating observation, interpretation, and judgment as a working habit, applied to one small case | OE-2, IR-1 | One-paragraph assessment of a supplied miniature case | EF-1, EF-2 |
| 02 | [Reading a conversation](lessons/02-reading-a-conversation.md) | Hosts, services, ports, sessions; layers as a reasoning tool rather than a memorization ladder | Framing a question about an unfamiliar exchange; describing before concluding | OC-1, OC-2, OE-1 | Narrated walkthrough of one capture: who talked to whom, and why | EF-1, EF-2 |
| 03 | [Names and expectations](lessons/03-names-and-expectations.md) | DNS resolution, caching, TTLs, resolver paths; what healthy name resolution looks like | Establishing expected behavior and legitimate variation before deviation has meaning | OC-3, OE-1 | Written baseline description of normal resolution for a given environment | EF-2, EF-3 |
| **M1** | [**Milestone 1: Foundational Triage**](lessons/milestone-01-foundational-triage/README.md) | **Multi-service triage: Stripping smuggled words, dual-layer reading, and CDN DNS baselines** | **Synthesizing 01–03 before touching encryption or failure signatures: objective discrimination under time pressure** | **OE-1, OE-2, OC-1, OC-2, OC-3, IR-1** | **1-Page Structured Triage Ticket Note & 4DX Scorecard Entry** | **EF-1, EF-2, EF-3** |
| 04 | [What encryption hides](lessons/04-what-encryption-hides.md) | HTTP and TLS; handshake metadata, SNI, certificates; the boundary of what is observable | Reasoning from partial evidence; naming the limits of a source | OC-2, OE-4 | Assessment of an encrypted exchange stating explicitly what cannot be determined | EF-2, EF-5 |
| 05 | [Vantage point and evidence](lessons/05-vantage-point-and-evidence.md) | Capture vs. flow vs. logs vs. endpoint telemetry; sensor placement, retention, gaps | Evidence planning: choosing sources for a question and knowing what each cannot answer | OE-3, OE-4, OE-5 | Evidence plan for a supplied question, with prioritization and rationale | EF-4, EF-5 |
| 06 | [Investigation 06](lessons/06-application-investigation.md), then [worked debrief](lessons/06-when-it-breaks.md) | Latency, loss, path behavior, MTU and fragmentation, policy effects | Causal models, competing explanations, discriminating tests, revising when a prediction fails | OC-4, IR-2, IR-3, IR-5, IR-6 | Diagnosis of a failure with alternatives considered and the discriminating evidence named | EF-3, EF-4, EF-8 |
| **M2** | [**Milestone 2: Path Failure & Encryption**](lessons/milestone-02-path-failure-and-encryption/README.md) | **Diagnosing path impairment vs server delays vs encrypted blindspots & silent fragment drops** | **Synthesizing 04–06: declaring visibility boundaries, perishability clocks, and causal domains without ping-pong** | **OC-2, OC-4, OE-3, OE-4, IR-2, IR-3, IR-5** | **1-Page Root Cause & Evidence Vantage Plan & 4DX Scorecard Entry** | **EF-2, EF-4, EF-5, EF-8** |
| 07 | [Investigation 07](lessons/07-outbound-investigation.md), then [worked debrief](lessons/07-when-its-suspicious.md) | Beaconing, tunneling, staging and exfiltration shapes; peer comparison and history | Resisting indicator-first labeling; holding benign and malicious explanations open together | IR-2, IR-4, IR-5, OC-3 | Assessment of ambiguous activity that argues both explanations before choosing | EF-3, EF-4, EF-6 |
| 08 | [Judgment and handoff](lessons/08-judgment-and-handoff.md) | Escalation paths, adjacent roles, proportionate action | Calibrated confidence; recommending action sized to evidence and risk; role boundaries | JU-1, JU-2, JU-3, JU-4, CT-1, CT-2, CT-3, CT-4 | Two products from one analysis: a peer handoff and a leadership summary | EF-6, EF-7 |
| **M3 / 09** | [**Capstone & Final Evaluation: Encrypted Outbound Traffic**](lessons/09-capstone-encrypted-outbound-traffic/README.md) | **Whole-chain synthesis: Encrypted outbound triage, staged evidence revision, calibrated handoff, and transfer case** | **Integrating Lessons 01–08: Autonomous performance under uncertainty without supervision** | **All domains (OE, OC, IR, JU, CT, LR-1–LR-4)** | **Full Triage Brief, Staged Revision, Leadership Handoff & Transfer Response** | **EF-1 – EF-8** |

## The capstone already exists

Lesson 09 does not need to be authored from scratch. [PILOT-001 — Encrypted outbound traffic](lessons/09-capstone-encrypted-outbound-traffic/README.md) is already built as a full-chain performance experience with a staged evidence release, a revision task, a transfer case, and a review guide. It is the natural capstone.

Whatever a run exposes about the capability and evidence models is cheaper to fix than to leave standing under nine lessons. See [run records](lessons/run-records.md).

The pilot's DNS fragmentation transfer case also belongs to lesson 06's subject matter and can seed that lesson's worked example.

## What is written, and why these first

01, 05, and 08 are authored — the three modules that can be built without capture data.

lessons 01 and 08 bracket the course: lesson 01 establishes the habit the whole sequence rests on, lesson 08 the product it builds toward. Writing the ends first tests the outline from both directions before the middle is committed to.

Lesson 05 was originally scoped here as lab-gated. That was wrong, and the correction is worth recording: lesson 05's work product is an *evidence plan*, which is reasoning about what sources can and cannot answer. Producing one requires a described environment, not an accessed one. The lab exercise — configuring a sensor, running a capture, discovering what a tap actually sees — remains worth building, but it is an addition to lesson 05 rather than a precondition for it. The lesson states this limit explicitly.

## Why the capstone has no capture

Lessons 02, 03, 04, 06 and 07 all work from packet captures. Lesson 09 does not, and that is deliberate rather than an oversight.

The capstone supplies nine evidence items across change records, DNS logs, flow data, TLS metadata, endpoint process records, peer comparison, proxy categorisation, a user report, and software inventory. Its difficulty is **integrating sources that disagree in scope and reliability** — which is [lesson 05](lessons/05-vantage-point-and-evidence.md)'s capability, and the one that actually decides real cases. Handing the learner a capture instead would narrow the exercise to the skill they just spent five lessons practising.

Put another way: the middle of the course teaches you to read evidence. The capstone tests whether you can decide when the evidence is partial, mixed, and pointing in different directions. Those are different things, and only the second one is what the job is.

If a future version adds a capture, it should be *in addition to* the nine items, replacing the prose in E-03 and E-04 so the learner derives those observations instead of being given them — not as a substitute for the rest. Worth deciding after someone has actually run it, not before.

## Capability coverage

Checked rather than assumed. Of the [capability model](docs/capability-model.md)'s 27 statements:

- **23 are named as targets by lessons 01–08** — every statement in the OC, OE, IR, JU and CT domains.
- **The four LR statements — learning and model revision — are reached only by the capstone.** Its revision task exercises LR-1 and LR-2, its transfer case LR-3, and its review guide's insistence that a learning need be specific rather than "study all of DNS" is LR-4.

That concentration is worth being explicit about, because it has a consequence: **a learner who stops before the capstone is never asked to revise a model under new evidence.** Lessons 02 through 07 each end in a work product that is written once. Only lesson 09 stages evidence so that a first answer has to be reconsidered.

Whether that is a flaw or the correct design is a real question, and running the course is what answers it. The argument for leaving it: model revision needs something substantial enough to be wrong about, which the smaller lessons do not provide. The argument against: it is the capability most likely to distinguish a good analyst, and it gets one exposure at the very end.

## Known gaps

Every lesson is authored. Two carry gaps they declare in their own text rather than hiding.

**Lesson 06** teaches five failure signatures — refused, dropped, reset mid-transfer, slow-but-correct, and fragment loss. The fifth is the one worth having: it is the only fault in the course that leaves *no trace shaped like a fault*, and it is the mechanic behind the capstone's transfer case. Packet loss and induced latency are still missing, because generating those needs traffic impairment (`netem`) the [capture lab](lab/README.md) cannot produce without privileges.

**Lesson 07** uses lab-generated shapes, not real adversary traffic. The reasoning transfers; the specifics do not. [R004](docs/research/R004-pcap-and-telemetry-sourcing.md) cleared CIC and Stratosphere/CTU-13 for exactly this, and reworking the lesson against captured intrusion traffic is the intended next step. Anything downloaded still has to clear the [validation gate](lab/validate-captures.py).

The larger gap is neither of those. **No lesson has been used by a learner.** Until that happens, the sequence is a design proposal that reads well.

## What this plan does not establish

Per the baseline's Standing Qualifications: no proficiency levels, mastery thresholds, scoring, completion criteria, or assessment validity are defined here. Lesson work products are evidence for review and feedback, not scored artifacts. The course sequence is a design proposal, not a validated learning progression.

## Open questions

These were open while the course was being written. One is still open.

1. ~~**Who is the learner?**~~ **Answered for design:** the primary learner is an experienced general-IT practitioner entering a first dedicated analysis role, with broad but uneven prior technical knowledge and no assumed analysis or tooling experience. Less-experienced learners may use optional support; their inclusion does not reset the pacing baseline.
2. **How is it delivered?** Self-guided like PILOT-001, or instructor-led with live review? This determines whether feedback is a review guide or a person, which in turn determines whether EF-8 is reachable in lessons before lesson 09.
3. ~~**What is the time budget?**~~ **Answered by construction: about 18 hours.** Lessons 01–08 state 17 hours between them and the capstone adds 60–90 minutes. If a delivery needs less, the honest move is cutting whole lessons rather than thinning all of them — though note that 02 through 07 each depend on the one before.

