# Provisional 4C/ID task-class blueprint — NADF, LNK and ATF

**Date:** 2026-12-03. **Status:** proposed design, not an adopted curriculum or validated assessment. Read alongside the [CTA and constituent skills hierarchy](2026-12-03-cognitive-task-analysis-4cid.md). This is a bounded design deliverable requested by the maintainer, not another governance layer. The [current course](../../COURSE.md) remains runnable; [Book 1](../../BOOK-1.md) remains the working narrative architecture. No changes to either or to LNK's authoring contract are made here.

Design basis: [4C/ID model](https://www.4cid.org/about/) and van Merriënboer, Kirschner & Frèrejean, *Ten Steps to Complex Learning*, 4th ed. (2024). Whole tasks vary within a class, complexity rises between classes, task support fades within each class and returns as complexity rises. Supportive information addresses nonrecurrent reasoning, procedural information recurrent execution at point of need; additional part-task practice is selective, after introduction in whole-task context. This proposal adapts the usual assessment/progression design to NADF's explicit prohibition on unvalidated scores, mastery thresholds and proficiency claims.

## 1. The invariant whole task

Given an alert, operational concern or earlier assessment and authorized evidence access, produce a defensible, actionable and revisable network assessment for the right decision owner. Frame the question; establish context and evidence limits; construct credible explanations; check a discriminating prediction; make or defer a proportionate judgment; communicate an actionable handoff; revisit when feedback or later evidence warrants it. These are interdependent moves, not a rigid seven-step procedure. Simplify the environment or supply parts of the work rather than deleting the decision and handoff. Even a first case can have a short follow-up outcome.

Target learner: general IT practitioner with uneven causal models, entering first dedicated defensive analysis role. No certification, tool-proficiency or ATF prerequisite gate. Case materials default to Security Onion-indexed fields and Hunt-style evidence; packets or native logs are purposeful pivots, not the default entry. Static evidence packets remain useful when installation is impractical. Live tool performance is a different observation from written reasoning.

The five CTA functions 1–5 recur in each class; function 6 (maintain/revise) begins with simple feedback and matures into longitudinal operational assessment. Scope remains analysis and handoff, not execution of incident containment, detection engineering, platform administration or malware handling. Book 2 proactive hunting is a related but separately scoped whole task.

## 2. Complexity controls (design choices, not validated levels)

| Dimension | TC1 bounded triage | TC2 evidence selection | TC3 competing explanations | TC4 operational judgment | TC5 longitudinal judgment |
|---|---|---|---|---|---|
| Environment | One known host/service; supplied context | Few entities, multiple sources | Multiple hosts/peer groups or services | Multiple teams, dependencies and business effects | Persistent environment, changes over shifts/weeks |
| Evidence | Small, stable, adequate for bounded answer | Select relevant sources; one visibility gap | Mixed signals, confounders, uncertain associations | Incomplete/conflicting or staged evidence; expiring sources | Unequal observation windows, drift, historical assumptions |
| Explanation | One obvious and one credible alternative | Network vs application or visibility hypotheses | Benign and concerning explanations with similar surface | Multiple technically plausible explanations plus action trade-offs | Earlier conclusion may become stale; distinguish actual change from coverage change |
| Decision | Recommend routine next action to named owner | Prioritize evidence and hand off unresolved question | Discriminate, defer or escalate based on evidence | Calibrate scope, urgency, reversibility and authority | Reopen, revise or sustain assessment; plan follow-up and communicate changed risk |
| Tool realism | Supplied indexed excerpts then small Hunt dataset | Search/pivot in synthetic indexed records | Multi-source query and comparison | Staged records, source requests, optional packet pivot | Persistent dated records, case history and evolving baseline |

No protocol defines a class. HTTP, DNS, TLS, connection states and application outcomes recur with increasing contextual demands. Increase few dimensions at a time during development, hold the remaining ones stable, and test whether learners perceive the intended complexity. Support and guidance are separate from case complexity: showing a solution does not make the underlying task less complex.

## 3. Whole-task inventory and support fade

Legend: **W** = complete worked task (learner explains reasoning); **C** = completion task with part of evidence plan or handoff supplied; **G** = conventional task with optional process prompts; **I** = independent unfamiliar task without solution-specific prompts. All rungs require engagement with the full decision, even where part is demonstrated or supplied. Independent does not ban normal job references; record help and distinguish unaided reasoning from resource use. Each row is a proposed design, not a claim it is already runnable. Existing materials are identified as reuse, adapt or new.

| Task | Scenario / learner work product | Reuse and development |
|---|---|---|
| TC1-W | Internal HTTP admin request denied; reconstruct Dana's reasoning, explain known/unknown and handoff | Lesson 01 Case A; adapt to explicit whole assessment and indexed excerpt |
| TC1-C | Routine DNS CDN change flagged; finish supplied evidence comparison and owner note | L03 baseline material; adapt as bounded case with context and partial solution |
| TC1-G | TLS connection appears unusual; supplied known service and small evidence set; short assessment with prompts | L04 visibility model; new bounded scenario, not full L04 exercise |
| TC1-I | File service access alert with a different client/response pattern; choose reasonable next action | New small indexed case; L01 independent case may supply structure, not same answer |
| TC2-W | Service reported down; compare connection states, application outcome and sensor position; handoff | L02/L05/L06 worked materials; adapt as one integrated task |
| TC2-C | DNS issue and incomplete resolver visibility; complete source selection and reasoning | L03/L05; new indexed evidence variant with incomplete plan |
| TC2-G | Slow encrypted application; request relevant evidence, predict what it can resolve, distinguish transport/app | L04/L06 and M2 excerpts; reduce complexity to one primary decision |
| TC2-I | Missing events in deny search plus service failure; determine whether absence informs cause | New case using ATF missing-evidence pattern and a staged authorized source response |
| TC3-W | Similar periodic outbound streams; compare benign vs concerning interpretation and next checks | L07 worked demonstration; preserve lab-generated-data caveat |
| TC3-C | Peer DNS/HTTP activity and rare destination; finish a partially worked hypothesis comparison | M1 and L07 evidence patterns; adapt to comparable complexity and indexed fields |
| TC3-G | Legitimate periodic cloud activity mixed with a concerning signal and a misleading aggregation | New Hunt-style dataset; partial support only; use ATF groupby and missing-field mechanics |
| TC3-I | Unfamiliar application with competing explanations and realistic asset/peer evidence; full assessment and handoff | New distinct indexed case; no recycled labels or hidden decisive evidence |
| TC4-W | Staged encrypted outbound activity after deployment; examine why initially reasonable judgment changes | L09 initial and follow-up packets; adapt into worked variant, reserve original for independent use if not revealed |
| TC4-C | Operational disruption with expiring evidence and competing owner requests; finish a scoped recommendation | M2 structure; adapt so information value as well as expiry determines collection priority |
| TC4-G | Shared service failure and possible compromise; conflicting endpoint and network records; two audience handoffs | L08 and capstone pattern; new evidence, timed release of follow-up |
| TC4-I | Independent unfamiliar multi-source case, then staged follow-up and revision | L09 original only if unexposed; otherwise new parallel case; preserve peer/leader handoff |
| TC5-W | A previously ordinary service changes ownership or behavior; review dated prior assessment and revised reasoning | Book 1 episodes 7/8/14 concepts and capstone revision; new persistent records |
| TC5-C | Repeat case across two shifts; sensor coverage changed; complete comparison and follow-up note | New synthetic longitudinal dataset; use TC2 visibility and TC3 baseline reasoning |
| TC5-G | Several historical incidents with varying peer groups and business schedules; revisit competing priorities | New case history and event windows; optional prompts about comparability |
| TC5-I | Reassess an unfamiliar evolving service across multiple dated windows; defend change/no change and next owner/action | New persistent case; separate delayed transfer check, not a re-reading of the same answer |

Twenty proposed tasks are a starting inventory, not a required number of lessons or fixed dosage. Additional variants are warranted only where observations show narrow transfer or premature fading. The independent task should not be a harder case disguised as less guidance. Rebalance if peer review finds class-internal complexity mismatch.

### Coverage against the CTA

Each class coordinates framing (CTA 1.1–1.3), evidence (2.1–2.5), explanation (3.1–3.3), testing (4.1–4.4), and communication (5.1–5.3), at its complexity envelope. TC1 supplies most context, sources and routine execution in the worked task; TC2 exposes selection and missingness; TC3 increases hypothesis and correlation demands; TC4 adds decision cost, authority and staged revision; TC5 adds explicit 6.1–6.3 historical comparison. In TC1–4, function 6 is sampled by feedback and revision rather than prolonged operational monitoring. Queue prioritization (1.3) and ongoing monitoring remain underrepresented and require real practitioner cases before expanding.

## 4. Components 2–4: support mapped to task classes

| Class | Supportive information (mental models and nonroutine strategies) | Procedural information (just in time, recurrent) | Additional part-task practice candidates |
|---|---|---|---|
| TC1 | L01 observation vs inference; L02 layers/actors; L03 normal DNS; LNK Portland foundational stories | Open correct dataset/time range, inspect field meaning and units; cite exact event | Retrieve event by ID/time and distinguish source/destination after use in task |
| TC2 | L04 TLS boundary, L05 vantage and source limits, L06 causal failure models; Book 1 prediction | Filter dataset/host/time, expand event, record source provenance; compare null vs missing under documented schema | Repeat filter and coverage checks across varied values; verify known result and recover from bad query |
| TC3 | L07 competing explanations, peer baseline, expected vs atypical; Book 1 episodes 7, 11, 12 | Groupby, sort, pivot and inspect underlying events; field mappings specific to source | Repeated grouping and pivot execution with missing-value cases; compare grouped/ungrouped result |
| TC4 | L08 risk/authority/handoff, L09 staged revision and evidence trade-offs; Book 1 13/14 | Document evidence requests and identifiers, record assessment revision and owner per local procedure | Reproduce case evidence links and correct time boundaries under varied conditions, only if friction warrants |
| TC5 | Book 1 longitudinal environment, baseline drift, changed observation coverage, stale model revision | Retrieve prior case, align comparable time windows, export/save comparison | Repeated date/window alignment and historical pivot only if needed |

Supportive material is accessible across the class, including LNK complete stories, worked cognitive strategies and ATF explanations. Routine how-to appears when the learner needs it and fades with fluency; do not use it to supply the desired analytical conclusion. ATF remains searchable, optional and unscored. It is not a second linear course. Normal documentation is permitted in authentic tasks; solution-specific prompts are recorded as guidance. Practice routine moves after the learner understands their purpose; selecting the best evidence, constructing hypotheses and disposition decisions are nonrecurrent, not automatic drills. The objective of extra practice is reliable execution under changed inputs, not arbitrary speed or memorizing UI labels.

Example: in TC3, demonstrate why grouping can hide missing values using the [Hunt primer](../../lessons/security-onion-groupby-primer.md). Then give multiple short datasets where the correct known grouping operations differ by mapping and missingness; let the learner compare counts to known input. In the whole task, the learner must still decide whether grouping is informative and what the result means. Imported capture fields differ from generated ECS-style fields; use [field names](../../lessons/field-names.md) and actual deployment mapping, never assert universal syntax.

## 5. Reuse map for the nine lessons, milestones, Book 1 and LNK

| Existing item | Proposed function | Treatment |
|---|---|---|
| [L01](../../lessons/01-what-the-analyst-is-for.md) | TC1 worked reasoning + small assessment | Reuse; add full next action and owner where needed |
| [L02](../../lessons/02-reading-a-conversation.md) | TC1/2 supportive conversation model and demonstration | Reuse packet pivot; add indexed entry and decision wrapper |
| [L03](../../lessons/03-names-and-expectations.md) | TC1/2 normal behavior, TC3/5 baseline comparisons | Reuse models and captures; add contrasting cases, preserve baseline limitations |
| [L04](../../lessons/04-what-encryption-hides.md) | TC2/4 supportive visibility model | Reuse; separate simple and complex cases |
| [L05](../../lessons/05-vantage-point-and-evidence.md) | TC2/4 source selection strategy | Reuse; add executable source requests and coverage evidence |
| [L06](../../lessons/06-when-it-breaks.md) | TC2/3 causal discrimination | Reuse; known impairment limitations remain |
| [L07](../../lessons/07-when-its-suspicious.md) | TC3 worked example and independent variants | Reuse reasoning; real-adversary data and independent variants missing |
| [L08](../../lessons/08-judgment-and-handoff.md) | TC1–5 handoff standards and TC4 strategy | Reuse; adapt audience and consequences by case |
| [L09](../../lessons/09-capstone-encrypted-outbound-traffic/README.md) | TC4 integrated case with staged evidence | Reuse or reserve, avoid answer leakage; written evidence, not a live tool assessment |
| [M1](../../lessons/milestone-01-foundational-triage/README.md) | TC2/3 candidate integrated task | Existing multi-service case more complex than TC1; adapt/split; do not treat milestone as validated score |
| [M2](../../lessons/milestone-02-path-failure-and-encryption/README.md) | TC4 candidate integrated task | Existing multiple faults and visibility tradeoffs; review overly rigid expiry-first rule |
| [Episode 3](../../lessons/e03-before-you-look/README.md) | TC1/2 prediction support and repeated check/revise | Reuse existing staged capture; not a complete independent SOC assessment |
| [Later case](../../lessons/09-capstone-encrypted-outbound-traffic/later-case.md) | Delayed TC4-related transfer sample | Keep unseen; fictional written case, not workplace validation |
| [Hunt 02](../../lessons/hunt-02-least-frequency-analysis/README.md) | Borrow groupby/cardinality methods as optional TC3/5 support | Book 2 whole hunting task remains distinct; verify actual workbench and dataset |

**Book 1 story order stays intact.** Episodes 1–3 support TC1 and TC2; 4–6 provide causal models for TC1–4; 7–9 serve TC2–5; 10–12 support TC3/4; 13–14 support TC4 and TC5 follow-up. The proposed 14-episode architecture and the currently published chapter numbering are not assumed identical. Use the explicit existing-material map in Book 1 for production, not a mechanical chapter-number-to-class conversion. A reader may enjoy the complete story first; an independent learner case must change the evidence and decision, not withhold the ending.

**LNK stays standalone.** Its [story-to-lab decision](https://github.com/cwarloe/learning-narrative-kit/blob/main/docs/research/PEDAGOGICAL_AGENCY_ARCHITECTURE.md) and [Crew Bonus pilot](https://github.com/cwarloe/learning-narrative-kit/blob/main/examples/excel-03-formulas-functions/practice.md) already demonstrate the worked-example/completion/independent pattern. For Harrowmere, select a real performance demand, then use a complete narrative to supply causal models, expert reasoning and consequences. No essential lab evidence or instructions should exist only in fiction; no narrative rewrites or new authoring process required for this pilot. A future optional task-first LNK brief can be considered after testing.

## 6. Performance evidence and adaptive guidance

Reuse the [evidence model](../evidence-model.md) and [run records](../../lessons/run-records.md). Collect first work product, selected evidence and query trace where available, explanation/prediction, initial judgment/handoff, and feedback/revision. Map to EF-1 framing, EF-2 observation, EF-3 model, EF-4 investigation, EF-5 evidence limitations, EF-6 judgment, EF-7 handoff, EF-8 revision/transfer. Observe the relevant parts of the whole task rather than add disconnected quizzes. For supplied cases, do not penalize missing unavailable evidence; appropriate deferral can be a strong outcome.

Reviewer questions: Is the question actionable? Can observations be reproduced? Do models fit technical and operational context? Are alternatives credible and checks discriminating? Is the uncertainty and action proportionate? Does the recipient know what to do? Does revision reflect new evidence rather than feedback mimicry?

Use review descriptively. If the learner cannot explain a routine operation, provide targeted procedural information and a comparable task; if an explanation is fragile, revisit the mental model and provide another varied whole task with appropriate guidance; if they coordinate the task with little support, try a more complex case with renewed guidance. This is formative selection, not a pass/fail rule, promotion gate or proficiency scale. Existing milestone and capstone documents contain scoring/checklist terminology despite the governing architecture's qualifications; this blueprint neither adopts nor validates it. Resolve that inconsistency separately if the maintainer chooses. Preserve normal job aids and record when they are used. Do not turn support withdrawal into a memory test.

For delayed transfer, use an unseen variant after a practical interval (the existing later case suggests 7–14 days, not a proven optimum). Distinguish retention, independent simulation, and authorized workplace application with reviewer; none substitutes for another.

## 7. Smallest useful next build: TC3 vertical slice

Reason for choosing TC3: existing Lesson 07 teaches the analytical distinction, ATF already has a Hunt-style interface, and the combination addresses the maintainer's indexed-telemetry fluency goal. This is a pilot slice, not an instruction to skip foundational learning or replace the course.

1. **W**: keep Lesson 07's two superficially similar streams as a worked assessment; add a concise indexed-first query trace and complete handoff, retaining the real capture versus lab-generation distinction.
2. **C**: adapt a different benign periodic DNS/service example with supplied context and partial hypothesis/evidence plan; ask learner to finish reasoning and handoff.
3. **G**: create a small synthetic indexed case where a missing field changes an aggregate, with optional neutral process prompts and a legitimate competing explanation.
4. **I**: reserve a separate case using a different application/alert surface, equivalent decision complexity and no solution-specific prompts; provide a reviewer-only discussion after first attempt. Later reveal one source to require justified revision.
5. **Support**: link relevant ATF field/normal-behavior references and Hunt primer. Add short repeated filtering/grouping/pivot practice only after actual friction is observed or a practitioner identifies a critical routine that needs fluency.
6. **Evidence**: run with a developing analyst and obtain experienced analyst review of the scenario and first handoff. Record query results, first attempt, feedback, revision and novel delayed case in existing run records.

Technical acceptance before calling a new case runnable: every referenced source exists; all synthetic records labeled; fields/units internally consistent and documented; expected queries independently checked; missingness behavior and time windows tested; all decision-relevant evidence available when promised; no answer leakage; review guide accepts defensible alternatives. Browser and deployed-SO checks are distinct; a simulator test cannot establish real indexing behavior. Link the pilot from the current lesson only after it works; don't create a parallel curriculum site.

## 8. Open validation decisions

- Interview/observe practitioners using the CTA probes. Task-class boundaries, recurrence classifications and difficulty dimensions are hypotheses until then.
- Decide whether longitudinal monitoring is required for Book 1 completion or a subsequent track after evidence; this blueprint treats TC5 as extension, not an existing completion requirement.
- Existing synthetic data, L06 impairment gaps, L07 adversary corpus licensing and real Security Onion end-to-end validation remain unresolved; do not invent results.
- No interviews, learner trials, executed labs or browser tests were performed in this design pass. One AI reviewer performed the design; no separate agent or independent SME review occurred.
- First action remains a real learner run (see [roadmap](../../ROADMAP.md)); if one can be arranged, the initial L01 run can proceed now without waiting for TC3 development.

**Recommendation:** build only the TC3 slice as a reversible experiment, validate the constituent hierarchy with practitioners in parallel when feasible, and revise the blueprint from observations before developing the other task classes. Preserve the existing nine lessons, milestones, Book 1 story and LNK standalone model.
