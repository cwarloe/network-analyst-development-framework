# Cognitive task analysis — network analyst performance (4C/ID input)

**Date:** 2026-12-03 · **Status:** desk-analysis hypothesis, not practitioner-validated.
**Purpose:** identify constituent skills and cognitive demands before redesigning learning tasks. This is a research input, not a governing architecture, assessment rubric, curriculum, or new workflow.

## 1. Scope and evidence

Target: an analyst in a first dedicated defensive network-analysis role, using Security Onion/Elastic indexed network telemetry, with endpoint/asset/service context supplied where authorized. The whole task is to turn an ambiguous network alert or operational question into a defensible, actionable and revisable assessment for the appropriate decision owner. Incident containment execution, detection engineering, malware reverse engineering, policy/compliance and platform administration are outside this slice. Continuous monitoring and longitudinal reassessment are included as proposed extensions; vulnerability and control evaluation remain unresolved scope choices, not silently included.

Five analytical lenses were applied by one AI reviewer: CTA, SOC practice, 4C/ID design, human factors, and transfer. No independent AI agents, practitioner interviews, observations, production data, or learner experiments were available. Do not interpret convergence across these lenses as independent corroboration.

Evidence keys used below:
- **N**: [NICE role mapping](R007-nice-role-mapping.md), checked in that record against NICE v2.2.0 PD-WRL-001; external anchor [NIST work-role descriptions](https://www.nist.gov/itl/applied-cybersecurity/nice/nice-framework-work-role-videos). Role statements are broad work descriptions, not a complete CTA.
- **C**: [existing capability model](../capability-model.md) and [evidence model](../evidence-model.md); proposed local design claims, not field observations.
- **L**: [course](../../COURSE.md), [Book 1](../../BOOK-1.md), [Lesson 01](../../lessons/01-what-the-analyst-is-for.md), [Lesson 07](../../lessons/07-when-its-suspicious.md), [capstone](../../lessons/09-capstone-encrypted-outbound-traffic/README.md). Examples demonstrate what is currently taught, not how professionals necessarily behave.
- **A**: [ATF documentation](../../atf/README.md), [assumed knowledge](../assumed-knowledge.md), [groupby primer](../../lessons/security-onion-groupby-primer.md). Actual indexed field semantics and deployment differences require verification; ATF is a synthetic simulator.
- **F**: [2025 NDSS USEC field study of Tier-1 alert investigations](https://www.ndss-symposium.org/ndss-paper/auto-draft-595/). Its abstract reports variations across alert types and analysts and an information-gathering improvement from a support tool. This supports adaptive investigation and contextual aids, not the exact proposed hierarchy.
- **H**: [Alert Fatigue in Security Operations Centres: Research Challenges and Opportunities](https://doi.org/10.1145/3723158), a source for workload and human-factors concerns, not local estimates of error frequency.
- **D**: [van Merriënboer & Kirschner, Cognitive Architecture and Instructional Design: 20 Years Later](https://doi.org/10.1007/s10648-019-09465-5); [4C/ID design choices for simulation and transfer](https://pmc.ncbi.nlm.nih.gov/articles/PMC9951482/).
- **M**: [Militello & Hutton, Applied Cognitive Task Analysis](https://uwe-repository.worktribe.com/output/9887104/applied-cognitive-task-analysis-acta-a-practitioners-toolkit-for-understanding-cognitive-task-demands); task diagram, knowledge elicitation and scenario interview are methods for subsequent practitioner work, not completed here.

External papers were consulted through indexed abstracts/records; not a systematic literature review. Every numbered skill below is an analytical proposal, even if supported by a source. No new validated proficiency thresholds, scores or job grades are established.

## 2. Task diagram and constituent hierarchy

The hierarchy describes dependencies and composition, not a compulsory workflow. The analyst may begin with a finding, alert, queue or question; evidence can send them back to any earlier function. A parent depends on the combination of its children. All siblings are coordination relationships unless a prerequisite is explicitly identified.

Classify at the leaf level: **R** = recurrent under stated conditions (consistent rule/procedure); **NR** = nonrecurrent (case-sensitive cognition). Frequency alone does not make a skill recurrent. A parent combining both is mixed. Do not automate disposition or substitute a mandatory checklist for judgment.

### 0. Produce and maintain a defensible network assessment (mixed)

| ID and constituent skill | Type | Existing capability | Basis and observable work |
|---|---|---|---|
| **1. Frame the decision and context** | mixed | | |
| 1.1 Capture alert identifiers, timestamp/zone, source, and reported condition in case record | R | OE-1, CT-1 | C/L; reproducible case reference |
| 1.2 Reframe alert assertion as question; identify purpose, asset, decision owner and consequences | NR | IR-1, OC-1 | N T1112/T1387, C/L/F; bounded question |
| 1.3 Determine urgency and scope using business criticality, time sensitivity and competing work | NR | OC-1, JU-4 | C/H/F; justification and reassessment trigger |
| **2. Establish evidence and visibility** | mixed | | |
| 2.1 Set dataset, time range, and relevant field filters; verify query syntax and results | R | OE-1, IR-4 | A/C; query trace with time zone and dataset |
| 2.2 Expand fields, group values, sort, and pivot on known correlation keys using local procedures | R | OE-1, IR-4, IR-5 | A, N S0859; reproducible event retrieval |
| 2.3 Verify field meaning and units against source mapping; preserve provenance and distinguish zero, null and missing | R for documented schema checks | OE-1, OE-4 | A/C; field/source record |
| 2.4 Decide which sensors, logs, entities and intervals are relevant and what each can establish | NR | OE-3, OE-4, IR-4 | N S0712/S0600, C/F; evidence plan |
| 2.5 Reconcile clock, direction, NAT, aggregation, collection, retention and encryption limits; decide whether absence is informative | NR | OE-4, IR-5 | C/A; explicit coverage and limitations |
| **3. Explain behavior and form hypotheses** | NR | | |
| 3.1 Model actors, services, dependencies, communication direction and expected event sequence | NR | OC-1–4 | C/L/A; causal representation |
| 3.2 Identify plausible benign and concerning explanations; distinguish typical from expected in this specific context | NR | OC-3, IR-2 | N T1348/T1299, C/F; credible alternatives |
| 3.3 Predict observable differences, including what would contradict the leading explanation | NR | IR-3, OE-5 | C/L; discriminating predictions |
| **4. Test and revise explanations** | mixed | | |
| 4.1 Choose next check by expected information gain, cost, availability and decision impact | NR | IR-4, OE-5 | C/F; prioritized check and rationale |
| 4.2 Execute a known query, pivot or authorized evidence request and capture reproducible output | R when mechanism and input are specified | OE-1, IR-4 | A, N S0600; query/request trace |
| 4.3 Correlate events across sources/time; resolve conflicting identifiers and distinguish correlation from causation | NR | IR-5, OC-4 | N S0859, C/F; linked timeline with limitations |
| 4.4 Revise, reject or retain explanations based on actual results; decide when to seek new evidence or stop | NR | IR-6, JU-4 | C/L; saved before/after reasoning |
| **5. Assess and communicate** | mixed | | |
| 5.1 Weigh evidence, articulate residual uncertainty and choose proportionate action/escalation/deferral | NR | JU-1–4 | N T1348, C/L; defensible decision |
| 5.2 Populate required ticket fields, evidence references, action owner and follow-up details per local procedure | R | CT-1, CT-3 | C/L; complete handoff record |
| 5.3 Adapt the handoff to recipient; separate observed facts from interpretation and judgment; negotiate role boundary | NR | OE-2, CT-1–4 | C/L; peer or manager can act without reconstructing case |
| **6. Maintain and improve assessment across time** | mixed, proposed extension | | |
| 6.1 Reopen tracked case, retrieve earlier assessment and compare like-for-like observation windows using local procedure | R | IR-5, LR-1, CT-3 | C/L; dated comparison trace |
| 6.2 Determine whether behavior, environment, coverage or analyst model changed; update baseline and case significance | NR | OC-3, IR-5–6, LR-1–2 | N/R007 structural gap, C/L; revised baseline and rationale |
| 6.3 Use feedback and outcomes to identify knowledge or procedure gaps; transfer revised strategy to a different situation | NR | LR-1–4 | C/L; subsequent work product and feedback |

Prerequisites are functional, not course gates: 2.3's source/field meaning and 2.5's coverage model constrain any inference from retrieved evidence; 3.1's expected-behavior model constrains 3.2/3.3; 3.3 informs 4.1; 4.3/4.4 constrain 5.1; 5.2/5.3 make 6.1 possible. Earlier handoffs and case updates can occur before full resolution. A routine rule is conditional on a known environment; unexpected field behavior, missing coverage or tool failure returns the analyst to nonrecurrent reasoning.

## 3. Knowledge audit: hypothesized expert cues and novice traps

These are candidate probes, not observations about real novices or claims about prevalence. Use them to ask experts for actual incidents, counterexamples, and observable cues.

| Cue or critical decision | Mental model / strategy | Plausible novice trap | Observable contrast / source |
|---|---|---|---|
| Alert title states intent, evidence states events | Separate observation, interpretation, judgment; test alert premise | Repeat label as fact | Reformulated question and linked record; 1.2/5.3, L01, N T1112 |
| Connection established; request denied or async job failed | Distinct network, transport, application, job and business outcomes | Treat TCP/HTTP success as end-to-end success | Explain which stage succeeded; 3.1, L02/later capstone |
| Client/server versus source/destination; egress versus response | Initiator, direction, byte counters, observer perspective | Reverse actors or infer transfer direction from total bytes | Annotated flow and source units; 2.3/3.1, A/L02 |
| No events after a search | Index scope, time, mapping, collection and retention | Assume absence of activity | Demonstrate query coverage and limits; 2.1–2.5, A/L05 |
| Regular connections / rare destinations | Expected behavior vs statistical atypicality; base rates; ownership | Treat periodicity or rarity as proof of compromise | Compare credible explanations and discriminators; 3.2–3.3, L07 |
| Long unique DNS queries, encrypted sessions | Protocol semantics, application purpose, visibility boundary | Infer content or intent from metadata alone | State what payload/process evidence would change view; 2.5/4.1, L03/04/07 |
| Two logs appear to match | Identity, time, NAT, multiplexing and shared infrastructure | Join on IP or timestamp alone | Explain linkage reliability and conflicting records; 4.3, C/A |
| Conflicting or disappearing evidence | Conditional belief revision, discriminating predictions, evidence expiry | Confirmation search, overconfidence, or endless exploration | Show what would reverse judgment and stop/escalate; 4.1/4.4/5.1, L09 |
| Isolation requested during business operation | Reversibility, consequences, authority and proportionality | Act on label without sufficient evidence, or delay without communicating risk | Distinguish recommendation from authority; 5.1/5.3, L08/09 |
| Same service seen weeks later | Baseline drift, sensor/config changes, stale assumptions | Reuse previous benign/malicious label | Compare dated baselines and scope; 6.1/6.2, Book 1/R007 |

## 4. 4C/ID design implications (not a curriculum)

R examples: once a learner has used a specific operation in a whole task, ATF can provide just-in-time procedural rules and targeted repetition of time selection, field lookup, inclusive/exclusive filters, groupby and pivots. A rule should include its conditions and failure indicators. Example: when reviewing a groupby, determine whether missing-field events have been omitted and use the deployment-supported inclusion mechanism; verify against the ungrouped result. Do not teach a universal missing-field syntax across tools. Part-task repetition is justified only if a routine is important, requires fluency, and lacks sufficient repetition in whole tasks.

NR examples: model normal behavior and evidence limits, generate competing explanations, choose next checks and decide proportionate action. Use mental models and cognitive strategies as supportive information (LNK stories, diagrams, NADF worked reasoning, ATF mechanism references). Let whole tasks vary protocol, alert source, business impact, coverage and competing explanations while retaining the integrated decision and handoff.

## 5. Crosswalk to actual material

| Function | Existing NADF | LNK / ATF contribution | Gap or next question |
|---|---|---|---|
| 1 Frame | L01; L08 | Narrative consequence and mentor modeling | Queue prioritization across competing cases not established |
| 2 Evidence | L02–05; groupby primer | ATF Hunt, normal behavior atlas, field mappings; Portland foundational systems | Deployment-specific schema and null/coverage checks; end-to-end live SO validation outstanding |
| 3 Explain | L02–04, L06–07 | Portland causal narratives; ATF technical mechanisms | Test prediction rather than just recall; mixed protocol cases |
| 4 Investigate | L05–07; capstone; Book 1 prediction episode | ATF missing-evidence scenarios and pivot practice | Capture actual search decisions and misleading/contradictory evidence, not just final answers |
| 5 Judge/handoff | L01, L07–09 | Narrative of consequences and role ownership | Observe actual peer acceptance and appropriate escalation |
| 6 Maintain/revise | Capstone delayed case; Book 1 persistent environment | Stories supply history, not evidence of learner performance | Persistent evolving telemetry and follow-up outcomes still needed |

LNK references: [authoring contract](https://github.com/cwarloe/learning-narrative-kit/blob/main/AGENTS.md), [story-to-lab model](https://github.com/cwarloe/learning-narrative-kit/blob/main/docs/research/PEDAGOGICAL_AGENCY_ARCHITECTURE.md), [Crew Bonus pilot](https://github.com/cwarloe/learning-narrative-kit/blob/main/examples/excel-03-formulas-functions/practice.md). The existing story-first mode remains valid for concept learning. A future task-first mode is optional; no change to LNK contract is proposed here.

## 6. Human factors and transfer challenges

Human-factors lens: avoid equating speed with quality. Record time spent orienting, searching, verifying, waiting on another team and writing separately where useful. Watch for context switches, query silently excluding data, alert-title anchoring and misleading visual patterns. A quick decision with a documented uncertainty and a sound follow-up can be preferable to lengthy collection. A checklist can reduce omissions but cannot establish intent. A simulator can teach query mechanics but must expose its schema and limitations.

Transfer lens: preserve first attempt, help used, subsequent feedback/revision and later novel task. Use a different protocol or alert surface with comparable underlying decision; avoid simply replaying an answer. Judge the observable evidence against the existing evidence families, not a new numerical rubric. A same-case comparison can indicate change in approach but confounds memory; a delayed unfamiliar case can sample retention/transfer but does not establish workplace transfer. Authorized workplace opportunity and independent reviewer are necessary for workplace claims.

## 7. Practitioner validation — the next empirical step

Use existing [run records](../../lessons/run-records.md) for learner observation; expert elicitation is a different activity. Proposed practical starting sample: two experienced network/SOC analysts and one developing analyst, availability permitting; not a statistically representative sample. Use sanitized or synthetic evidence only, with authorization. No contact made.

Ask experts to reconstruct a recently resolved ambiguous alert and a case that required reversal or escalation. Establish timeline and decision points before probing. At each important point ask what they noticed, what they expected, what they ruled out and why, what information was unavailable, what an inexperienced analyst might miss, what would have changed their action, and which parts of their approach would change in another SOC. Ask them to demonstrate routine tool moves and show when those moves fail. Compare descriptions to actual sanitized artifacts or a scenario walkthrough; record disagreement and local constraints rather than forcing consensus.

Stress-test the hierarchy on three existing cases: L01 HTTP 403 alert, L07 periodic outbound/DNS activity, capstone staged encrypted outbound assessment. Add one cross-shift or baseline-change scenario to test function 6. Record missing functions, alternative sequences and counterexamples to recurrent classifications. Observe a developing analyst working one bounded unfamiliar case without rescue, save their first product and compare with the expert evidence. Do not infer that a specific skill gap exists until observed.

## 8. Findings from the five review lenses

- CTA: the capability model is a useful abstraction; this decomposition adds conditional routine actions and dependencies but cannot elicit tacit knowledge without practitioners.
- SOC: include context, data provenance, missingness and escalation authority; no fixed alert-to-packet sequence fits all cases. Reopening and trend interpretation are not identical to initial triage.
- 4C/ID: split recurrent execution from nonrecurrent choice; practice whole decisions early rather than equating protocol chapters to task classes.
- Human factors: validate search fidelity, coverage, interruptions and error recovery; do not prescribe a universal decision speed.
- Transfer: distinguish unaided reasoning, tool fluency, delayed simulation and actual workplace performance. Existing delayed case is useful, not proof.

**Recommendation:** retain this as a provisional research input beside the current capability model. Validate with practitioners before adopting task classes or changing the lessons. For a first runnable improvement after validation, reuse L07 and the ATF Hunt simulator to test a varied independent case, including a missing-field or coverage ambiguity, and collect a reviewed handoff. Do not expand process or rewrite the course on the strength of this desk review.
