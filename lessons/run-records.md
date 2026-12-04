# Running a lesson, and recording what happened

Nine lessons exist. **None has been used by anyone other than their author.** Until that changes, the sequence is a design proposal that reads well, and every judgment in it is untested.

This file is how a run becomes evidence instead of an impression. It covers any lesson, not just the capstone.

## Which lesson to run first

| If your reader is… | Run | Why |
|---|---|---|
| A complete beginner | [01](01-what-the-analyst-is-for.md) | 90 minutes, no tools, no prerequisites |
| Technical, no analysis background | [02](02-reading-a-conversation.md) | First lesson with a capture — tests whether the packet-plus-Zeek format works at all |
| An experienced analyst | [09 capstone](09-capstone-encrypted-outbound-traffic/README.md) | The fullest test, and it stages evidence so a first answer must be revised |
| Willing to give you a day | 01 → 02 → 09 | Tests the entry point, the format, and the endpoint |

If you can only get one person for one hour, run **lesson 01**. It has no dependencies and every later lesson rests on the habit it builds.

## How to be in the room

The hard part of facilitating is **not helping**. The lessons are designed so that being stuck is informative, and a facilitator who smooths the path destroys the only data the run can produce.

- **Say almost nothing.** Hand over the lesson, say roughly how long it should take, and be available for questions. Do not walk them through it.
- **When they ask a question, note it before answering.** The question is the finding. Answer it afterwards if you like — but write down what they asked, at what point, and whether the lesson should have answered it.
- **Let them be stuck for longer than is comfortable.** Two silent minutes on a hard question is normal and productive. Rescuing them at thirty seconds tells you nothing.
- **Do not defend the material.** If they say a section is confusing, the section is confusing. Write it down; do not explain what it really meant.
- **Do not tell them the answer is coming later.** If they resolve something the lesson meant to be irresolvable, that is a finding about the lesson.
- **Watch where their eyes go.** In the capture lessons, whether they open the file at all — and whether they reach for Wireshark or the Zeek log first — says a lot about whether the workflow framing landed.

If you cannot be present, self-guided is fine and is how the material is written. You lose the stall data and keep the work product.

## What a run is meant to tell us

Not whether the learner is any good. **Whether the material and the models behind it describe real analyst work.** Record against these signals:

1. **Coverage.** Did the work product fall inside the six capability domains, or did some of it have no home? Work with no home is the most useful finding here.
2. **Observability.** Which evidence families (EF-1 through EF-8) actually appeared? Which stayed invisible, and was that the task's fault or the model's?
3. **Discrimination.** Did the review questions distinguish stronger reasoning from weaker, or did every answer look the same through them?
4. **Scaffold use.** What did they reach for, when, and did it unblock their reasoning or replace it?
5. **Friction.** Where did they stall, misread the task, or ask a clarifying question? Task-design problems and model problems look different and should be recorded separately.
6. **Time.** Actual against the lesson's estimate.

### Things worth watching for specifically

These are the load-bearing claims in the sequence. If any fails in a real run, it matters more than a wording fix:

- **Lesson 02** — does anyone separate *the connection worked* from *the request worked* without being told twice? The whole layered-evidence idea rests on that landing.
- **Lesson 03** — does the point arrive that the strange-looking DNS is *normal*, or does it read as a trick question? If it reads as a trick, the lesson is teaching cynicism instead of baselines.
- **Lesson 04** — does anyone conclude that the TLS 1.3 stream is more suspicious because less is visible? That is the error the lesson exists to prevent, so seeing it happen is a success for the run and a problem for the lesson.
- **Lesson 06** — do `REJ` and `S0` get different owners, or do both go to "the network team"?
- **Lesson 07** — does the benign case get argued seriously, or does everyone skip to the verdict? If the benign section is consistently thin, the task is not forcing it hard enough.
- **Any lesson** — does the self-review section get done at all, or abandoned once the work product is written?

## How to record a run

Add a dated entry below. Roughly a page. Include the learner's work product, or a summary, **only with their agreement** — note which was used.

- **Date and context:** when, how they were recruited, rough background, observed or self-guided, which lesson.
- **What happened:** where they went, what they produced, where they stalled.
- **Signals:** findings against the six above.
- **Revisions indicated:** specific changes to the lesson, the capability model, or the evidence model — or explicitly none.
- **Claims not supported:** what this run does *not* establish. One run establishes neither proficiency nor curriculum validity.

A run that changes nothing is still a result worth recording. A run that exposes a gap should produce a specific revision, not a general intention to improve.

## The template

Copy this, fill it in during and after the run, and hand the whole thing back. **Most fields can honestly be "nothing" or "didn't notice" — leave them that way rather than inventing something.** An empty field is data; a filled-in guess is noise.

You do not need to interpret anything. Record what happened; the analysis is my job.

```
RUN RECORD

--- before ---
Date:
Lesson run:
Learner background (one line, e.g. "8 years helpdesk, no analysis, no Wireshark"):
Observed live, or self-guided and handed back:
Did they read the narrative chapter first?  yes / no / n-a
Did they take the self-check first?  yes / no
  If yes, which items did they mark "no"?
  Did any of those actually cause trouble during the lesson?

--- timing ---
Started:
Finished:
Lesson's own estimate:
Any long break in the middle:

--- during (only if you were in the room) ---
Questions they asked, and roughly where in the lesson:
  1.
  2.
  3.

Where they stalled for more than about two minutes:

Anything they said out loud that surprised you (quote it if you can):

For capture lessons: did they open the capture at all?  yes / no
  If yes, did they reach for the packets or the log first?
  Did they run the tshark commands, or read the printed output?

Did they finish the self-review section, or stop after the work product?

Did they use the guided-practice rung, or skip to the work product?

--- the watch items ---
Only fill in the ones for the lesson you ran. "Didn't come up" is a fine answer.

L02 - did they separate "the connection worked" from "the request worked"
      without being told twice?
L03 - did the strange DNS read as normal, or as a trick question?
L04 - did they treat the TLS 1.3 stream as MORE suspicious because less
      was visible?
L06 - did REJ and S0 get different owners, or both "the network team"?
L07 - was the benign case argued seriously, or skipped?
E03 - did they edit fields 1-5 after the reveal?
      did they write "my prediction was wrong" for the case where the
      evidence simply stopped?

--- after ---
What did they say when you asked what the lesson was about?

Anything they told you was confusing, in their words (do not translate it):

Anything they thought was obvious or a waste of time:

Would they do another one?  yes / no / didn't ask

--- the work product ---
Attached / summarised / not kept   (pick one)
Did they agree to it being used?   yes / no
[paste or attach here]

--- your own read ---
One or two lines, entirely optional. What did you think went wrong?
```

### What to send me

The filled-in template and the work product, if they agreed. That is all.

Three things to resist, because they destroy the data:

- **Do not clean up their wording.** "I don't get why there's two of them" is worth more than "learner found the two-conversation distinction unclear."
- **Do not fill in fields you did not observe.** Self-guided runs legitimately have an empty "during" section.
- **Do not pre-diagnose.** If you tell me the problem is lesson 02's layer vocabulary, I will look there and may miss what actually happened.

### What I will do with it

Write a dated record below, and turn anything actionable into a specific change — to a lesson, to the capability model, or to [`docs/assumed-knowledge.md`](../docs/assumed-knowledge.md), which currently lists ~35 assumed concepts with **no evidence about which ones stop a real person.** One run cannot settle that list, but it can start moving items off it.

If the run changes nothing, I will record that too. A run that supports the current design is a result.

---

## The "Same Task Twice" Longitudinal Delta Protocol

Use the repeated alert to compare two work samples. This does not establish genuine capability growth by itself: learners may remember the alert, and intervening experience or feedback can change the response. The unfamiliar later case below asks a separate question and is not a calibrated equivalent of the baseline.

### The Protocol

1. **Day 0 Baseline ([`lessons/00-baseline-alert.md`](00-baseline-alert.md)):**
   - Before the learner reads any narrative or starts Lesson 01, hand them **Alert 00** (`SEC-3904`).
   - Timed 20 minutes, unguided, zero hints.
   - Collect their output: **Work Product A (Day 0 Baseline)**. Store it sealed in their record.
2. **Post-Capstone Endpoint (Day N):**
   - After completing Lesson 09 Capstone, hand them the **identical Alert 00** without prior warning.
   - Timed 20 minutes, unguided.
   - Collect their output: **Work Product B (Post-Course Endpoint)**.
3. **The 10-Minute Comparative Delta Debrief:**
   - Place Work Product A and Work Product B side-by-side with the analyst.
   - Discuss these five features in both samples. These are prompts for review, not a score or a required progression:

| Transformation Signal | What to examine in Work Product A | What to examine in Work Product B |
| :--- | :--- | :--- |
| **1. Supported claims** | Which ticket labels were accepted without checking their evidence? | Are intent claims supported, qualified, or explicitly left unresolved? |
| **2. Distinguishable claims** | Are observations and interpretations mixed together? | Can the reader distinguish facts, interpretations, and proposed action in any clear format? |
| **3. Layer Decoupling** | Collapses layers: "connection worked so data leaked". | Decouples layers: transport delivery (`SF`) vs. TLS encryption hiding payload. |
| **4. Visibility Boundary** | Claims to know what happened ("no data was stolen"). | States what the network evidence cannot establish and requests the appropriate endpoint evidence. |
| **5. Action Proportionality** | Nuclear or passive: "Isolate host!" or "Wait and see." | Calibrated: low-disruption check (query process table), stated decision breaker. |

---

## A fresh case after a delay

After the capstone and its immediate transfer case, offer [the later export case](09-capstone-encrypted-outbound-traffic/later-case.md) in a separate session, roughly 7–14 days later. This interval is a pilot choice, not a proven optimum. The case and its [discussion](09-capstone-encrypted-outbound-traffic/later-case-review.md) are ready to use without a lab.

Keep the first attempt and revision. In the existing run entry, record the actual gap,
related practice, time spent, help used, and the specific claims or decisions the
review changed. Do not infer understanding from the presence of a three-column layout
or preferred vocabulary. This check samples delayed reasoning on a fresh case; it
does not establish hands-on tool performance or workplace transfer.

Where feasible, agree with the supervisor on one authorized workplace handoff, time
and access to complete it, and a reviewer. Record whether the opportunity actually
occurred and what blocked application if it did not. Keep sensitive workplace material
in approved organizational systems. No learner outcomes are claimed until a run occurs.

## Records

No runs recorded yet. Nothing in this repository has been used by anyone other than its author.



## Security Onion case trial

### First pilot — Investigation 06

Set aside about 30 minutes for one learner who has basic TCP knowledge and has not seen the case findings. Before the trial, check that the learner can open their authorized Import lab. Use [First Hunt](dns-first-hunt.md) with its separate sample if they need a console walkthrough.

1. **Give the learner only [Investigation 06](06-application-investigation.md) and its linked capture.** Ask them to brief you as the shift lead. Let them choose how to investigate. If they get stuck, record their last query, what they expected, what they saw, and the help they requested. Keep an import or time-picker issue distinct from a wrong interpretation of a result.
2. **Save their first handoff before feedback.** Notice whether they tie each conclusion to evidence and route the follow-up accordingly. If they ask for missing operational context, use the [reviewer companion](06-application-reviewer.md) and record what you shared and when.
3. **Debrief a single consequential choice.** Ask, “Which event or packet changed your decision?” and “What could the client-side capture leave out?” Have them revise one claim or next step. Use the [existing run record](#the-template) to keep their first and revised handoffs, what blocked progress, and one lesson change the evidence supports.

## Historical TC3 formative trial design

<a id="tc3-formative-learner-trial-evaluation-revision-12"></a>

This section records the plan for the earlier browser prototype. Use the Security Onion case trial above for current investigations.

The trial proposed using [the TC3 pilot](https://cwarloe.github.io/network-analyst-development-framework/atf/tc3.html) when the volunteer already has enough general IT context to attempt a small SOC investigation. This does not replace the first Lesson 01 run recommended above. No human trial has yet been conducted. The evaluation specialist observes how the experience works; an experienced SOC analyst independently reviews the work for technical and operational defensibility. These are assignments for an actual run, not claims that independent reviewers have already been recruited.

**Before the trial:** obtain voluntary consent to retain synthetic work products, assign a pseudonym, record role experience and prior exposure to these cases or Hunt, use a fresh browser profile if needed, and check that the page, search, save, reveal and export work on that device. Do not collect employer data, real IPs, credentials or incident details; share exports privately with the agreed reviewer only. Do not open case solutions first. Budget roughly 60–120 minutes across sessions for B/W/C/G/I and 20–30 minutes for D; these are planning estimates to be replaced by observed time, not performance limits.

**Run:** B (optional but preferred for evaluation) before seeing any instructional case; save its initial assessment without feedback. W (worked), C (completion), G (guided), I (independent). Save first and revised notes before opening each discussion; after I's initial save, B's feedback becomes available. Export at session end; return after a suggested 7–14 days for D, recording actual delay and related practice. Normal references are allowed on B and I; for D use the stated initial unaided attempt then reference if needed, and record this difference when comparing. Record guidance used and interruptions. Don't force a participant to struggle indefinitely; ask permission before supplying help and record the exact intervention. A baseline seen after worked-example exposure is practice, not a pre-instruction measure. If I or D was previously exposed, treat it as practice rather than independent or delayed transfer evidence.

**Review:** read initial B/I/D notes without the corresponding follow-up, then look at the trace and revisions in temporal order. Compare descriptions, not numbers or scores. A query trail records what the tool did, not why the analyst chose it. Rejected syntax and field-reference access can identify possible instructional friction, not establish a knowledge deficit by themselves. Informed use of a job aid is not a failure. Evaluate each claim against what was available at the moment.

| Capability evidence | What the evaluation specialist observes | What the SOC reviewer checks |
|---|---|---|
| EF-1 framing | Whether the learner identifies a decision rather than repeats the ticket | Operational question, scope and appropriate decision owner |
| EF-2 observation | Whether relevant records are found and cited; confusion with query controls | Source, direction, time window, dataset and byte/count semantics |
| EF-3 model | Whether explanation predicts behavior beyond memorized labels | Protocol/service model, peer context and plausible expected variation |
| EF-4 investigation | Whether alternatives drive checks rather than arbitrary query accumulation | Discriminating prediction, justified evidence choice and feasible next source |
| EF-5 evidence evaluation | Whether missing fields, grouping and tool errors are noticed | Sensor coverage, null/missing distinction, no unsupported inference from absence |
| EF-6 judgment | Whether uncertainty and action change with evidence | Proportionate action and escalation, not treating detection labels as proof |
| EF-7 handoff | Whether another person could continue without reconstruction | Reproducible evidence, decision, limits, owner and next step |
| EF-8 revision/transfer | Whether first and revised work show a reasoned change; use of support on unfamiliar tasks | New evidence changes the model or justifiably leaves it unchanged; no hindsight penalties |

Use the existing run record above rather than a new scoring system. Attach the notebook export privately; record direct observations separately from interpretation. For each significant issue name the case, observable artifact, plausible alternative explanations and one proposed change. Classify the issue in prose as technical defect, interface friction, missing technical model, procedural support, analytical strategy, or insufficient evidence to diagnose. Disagreement between reviewer and facilitator is useful evidence; do not force consensus. Give feedback grounded in the actual work, allowing different defensible investigation paths.

**Decision after first run:** fix technical misinformation and usability blockers; change instructional support only where observed stalls or evidence justify it; retest changed cases with another unfamiliar learner. A credible independent handoff and changed explanation are evidence of performance on this pilot, not proof of learning gain or job transfer. B, I and D are different uncalibrated cases, so comparisons are qualitative and confounded by prior experience, case differences, feedback and resources. The delayed case samples a new situation after time has passed, not actual workplace transfer. Do not scale all five task classes or claim proficiency on the basis of one run. For a stronger later study use independent reviewers, more participants, comparable unfamiliar variants and, separately, authorized workplace observations.

**Dry-run status, 2026-12-03:** the evaluation lead inspected the code and evidence model and executed JavaScript with mocked DOM/storage. Thirteen checks passed for v1.2's baseline data, search errors, field references, first-note locking, baseline reveal gating, independent save, follow-up, revision and guided missing-field regression. A follow-up change makes B the first displayed case and flags prior case openings. These are implementation checks using synthetic notes, not participant data. Browser rendering, actual SOC reviewer acceptance, task complexity equivalence, participant recruitment and measured learning remain unverified. The next concrete step is one voluntary human trial with an experienced analyst reviewing its export.
