# Lesson 01 — What the Analyst Is For

- **Outcome:** Given an ambiguous ticket and several evidence sources, write an assessment that separates observations, interpretations and judgment, cites its evidence, and requests a proportionate next check.
- **Capability targets:** OE-2, IR-1. **Evidence families:** EF-1, EF-2.
- **Time:** 45–60 minutes. **Requires:** a text editor or notebook. No lab account or tool is needed for this reasoning lesson.
- **Before:** Complete the [baseline alert](00-baseline-alert.md) without looking at this lesson; retain that first response.
- **Story:** [The Word in the Ticket](../narrative/00-prologue.md). The evidence you need is reproduced below.

## The decision

A responder, application owner or manager needs to know what happened and what they can reasonably do next. The analyst makes the next decision safer by showing the evidence behind a claim, not by naming a threat faster than everyone else.

Imagine a ticket saying “data theft detected.” Do you have a measurement of data leaving a host, a detection rule's label, or evidence of unauthorized disclosure? Those are different facts. Start by identifying who or what made the claim.

| Move | Question | Example |
|---|---|---|
| Observation | What can another reader check in the source? | A log records an outbound transfer of 4.2 GB. |
| Interpretation | What could that mean, given the context? | It could be a backup or an unauthorized transfer. |
| Judgment | What does the evidence warrant now? | The purpose and authorization are not established. |
| Next check | What would change the decision? | Ask the backup owner whether that destination and window are approved. |

A statement about a report is an observation **about that report**, not automatically proof that its content is true. “Six users reported slowness” is different from “the network was slow.”

## Worked example — The Word in the Ticket

Ethan receives the reporting-service ticket, SEC0004021: “Possible unauthorized access attempt — internal file service.”

| Evidence ID | Source | What it records |
|---|---|---|
| A1 | Ticket | A detector flagged a possible unauthorized access attempt. |
| A2 | First connection and HTTP record | 192.0.2.10:42876 → 198.51.100.20:80; normal TCP close (SF); GET /api/v2/export?page=1; HTTP 200; User-Agent harrow-sync/3.21. |
| A3 | Second connection and HTTP record | Same IP pair, source port 42886; normal TCP close (SF); GET /api/v2/admin/users; HTTP 403; same User-Agent. |
| A4 | Timing | Starts roughly 0.4 s apart. The second TCP conversation lasted approximately 0.00019 s. |

Dana asks where Ethan found “probing.” It came from the ticket's claim, not the evidence.

A 403 is a response reporting refusal; it is not proof of malicious intent. An IP or User-Agent is not a verified person or executable. A successful response to a path named export doesn't establish that a file export took place.

**Watch the reasoning change:** Dana initially uses the second conversation's short duration to argue that a human could not have chosen the second action. She corrects herself: the duration measures that one connection, not the interval in which a person could have acted. Matching User-Agent strings and close timing make a shared workflow plausible, but do not establish who initiated it.

Trace the claim transitions:

| Observations | Plausible interpretations | Judgment and next check |
|---|---|---|
| A2 and A3: two successful TCP conversations, with HTTP 200 and 403 respectively. | Expected application behavior, unexpected client behavior, or attempted unauthorized access could each produce a refusal. | The administrative request was refused. Its purpose, authorization and origin process remain unverified. |
| A2–A4: same IP pair and User-Agent; close timing. | A shared software workflow is plausible; header and IP alone do not confirm it. | Ask Leah, the application owner, whether the sync workflow normally makes both requests; obtain endpoint/process evidence if needed. |

**Complete work product (to the application owner):**

> SEC0004021: The recorded source opened two connections to the reporting service approximately 0.4 seconds apart. The export-named GET returned HTTP 200 and the administrative GET returned 403 (A2–A4). The records do not establish a successful export, a specific user, or unauthorized intent. The matching User-Agent makes a shared workflow plausible. Can you confirm whether the sync workflow is expected to call these endpoints and provide the corresponding service or client record? The evidence alone does not justify disruptive containment; follow the local escalation procedure if other evidence or policy requires it.

This is not saying the event is harmless. It is giving the owner an answer and a way to improve it.

## Guided practice — Portland complaints

The service desk forwards: **“Portland intranet slow; network team says network is fine.”** The application owner needs to decide which team should investigate next.

| ID | Supplied evidence |
|---|---|
| B1 | Six Portland users reported delay between 09:00 and 11:00. |
| B2 | Monitored Portland uplink utilization peaked at 34% in that period. |
| B3 | Intranet application server CPU averaged 88% in that period. |
| B4 | No matching reports are recorded from two other offices in this ticket queue. |
| B5 | One Portland user reported that the delay started after yesterday's update. |

Write your three-column record before asking for feedback:

1. Underline words in the ticket that are claims or characterizations rather than evidence of cause.
2. Label B1 and B5 as reports. For B2–B4, identify what was measured or counted and the missing scope.
3. Write a testable question that separates at least two explanations.
4. Draft a short response to the application owner with one targeted next check. Say how its result would change whom you involve.

If stuck, compare the difference between a measurement of utilization and a measurement of user response time. Ask the reviewer for feedback after you save your first draft; do not look at the independent case's solution.

## Independent practice — restricted appliance

A security analyst forwards a ticket: **“Possible DNS tunneling on a perimeter appliance.”** The shift lead must decide whether the available evidence warrants an immediate disruptive action or a focused investigation.

| ID | Supplied evidence |
|---|---|
| C1 | Source SRV-DMZ-02 generated 340 DNS queries to subdomains of updates.example-vendor.net from 13:00 to 14:00. |
| C2 | The recorded queried names contain 28–34-character labels that appear random to the ticket author. |
| C3 | The retained records show a recurring query pattern at similar volume on all previous 14 days; no older records are available. |
| C4 | Asset inventory identifies the source as a vendor appliance; its vendor documentation is unavailable in the ticket. |
| C5 | No interactive login is recorded during the incident window. The source does not enumerate service processes. |

Without reusing the Portland answer, produce a three-column record and a concise shift-lead handoff. Cite evidence IDs; identify what you believe warranted, what is uncertain and which specific next check could change your disposition. Do not perform an external lookup or change a system; this is a supplied written case.

Optional help, in increasing detail: ask your reviewer for the first nudge, then the conceptual reminder, then the scaffold in the [reviewer companion](01-what-the-analyst-is-for-reviewer.md). Record which help you requested. Keep the original attempt even if you revise.

## Review and carry forward

Keep your original Case C response. After reviewing it with a peer or the separate reviewer companion, add a revision explaining **what changed and why**. Do not silently rewrite your first judgment.

The portable desk habit is simple: cite the observation; mark the interpretation; give a bounded judgment and a next check. On an authorized shift, ask a peer to review one real ticket for this separation; use only locally approved evidence and do not export operational details.

In [Who Is Talking to Whom?](../narrative/01-who-is-talking-to-whom.md), Leah asks a question that careful phrasing alone cannot answer. In [Lesson 02](02-reading-a-conversation.md), you will inspect the actual story capture to determine what the service returned.

This lesson develops reasoning from provided evidence, not observed tool performance, scoring or demonstrated proficiency.
