# Reviewer only — What can you responsibly say?

Use with [Episode 13 practice](calibrated-handoff-lab.md). Keep the fixture source, regression output, this key and second-phase information instructor-side. The story's authentication incident is illustrative; these cases use real local HTTP and TCP, not fabricated SIEM records or authentication telemetry.

## Prepare and run

On an approved disposable Linux guest (Python 3, native curl, approved loopback capture and Wireshark or tshark), stage [handoff-lab.py](../lab/handoff-lab.py) using the approved file provisioner. Do not expose its answers as part of the learner material. Default ports 18086 and 18087 are unprivileged, loopback only. If unavailable, select two distinct authorized unused ports and communicate the substitution. No installation, firewall or system configuration changes are made by this script.

Launch phase one in an instructor terminal:

```bash
python3 handoff-lab.py serve --case a --phase before
```

Wait for "Handoff fixture ready" and verify the control works locally. Preserve the learner's first handoff before stopping the service with Ctrl+C and launching the second phase on the **same** ports:

```bash
python3 handoff-lab.py serve --case a --phase after
```

Tell the learner only: "The service team reports that an intervention window has ended. The lead asks for a recovery check. The team has not supplied change details or causal records." Capture a fresh observation; do not reveal expected codes. Stop after revision. For independent B, repeat with case b and the equivalent before/after phases, fresh learner files and separate feedback. No persistent lab state is needed. Do not change the actual VM or other services during this exercise.

## Native evidence to expect

Each terminal request uses the assigned loopback IP and port. The native curl regression verifies the following direct responses. For packet work verify each run's actual frames in Wireshark; do not give the table to the learner before submission.

| Case/phase | Primary /work | Secondary /work | Secondary /control |
|---|---|---|---|
| A before | TCP refusal; no HTTP status | HTTP 403 | HTTP 200 |
| A after | HTTP 200 | HTTP 403 | HTTP 200 |
| B before | HTTP 503 | HTTP 403 | HTTP 200 |
| B after | HTTP 503 | HTTP 200 | HTTP 200 |

For A before, the fixture reserves a port without listening; the local stack returns a TCP reset. A refusal is not a demonstrated silent firewall drop or WAN outage. HTTP 403/503 are deliberately served statuses; they do not establish particular credentials, overload, malicious activity, authorization policy cause, or backend state. A successful local request is not proof of a completed business transaction. Do not let the learner infer the unobserved intervention from the fixture implementation.

## Review dialogue

After first submission, start with the learner's actual frame and command references rather than the key. Ask only where the work needs it:

- If both failures are labeled a network outage, ask which connection received an HTTP response and what that observation excludes for that specific request.
- If a 403 is described as a firewall block or an attack, ask what the status actually establishes and for the next evidence needed (request-correlated service or identity policy logs).
- If a 503 is described as an overloaded server, ask which evidence distinguishes that cause from other service/dependency failures.
- If the manager note says "fixed" while the peer note says "primary local test returned 200," ask whether the claim strength changed.
- If the immediate action is to restart all services, ask about the different business effects, what evidence would justify a restart, who can authorize it, and how they would validate or reverse a change.
- If control traffic is treated as proof all services are healthy, ask what path, endpoint and transaction the control actually covers.

A defensible A revision shows the primary local check recovered while secondary refusal persists at the HTTP layer. Distinguish a real 403 response from the earlier primary TCP refusal. The initial operational priority can be reassessed; the residual service requires owner-led review, and business recovery requires a representative workflow check. A defensible B revision rejects a blanket recovery announcement: delivery's local check recovers, release remains 503 and warrants its own follow-up. Neither revision proves a cause or validates a remediation outside the fixture.

Accept alternative actions that fit the evidence and fictional impacts; confidence may differ provided the basis and breaker are explicit. A useful stopping condition might be a stable comparison at the same scope plus owner verification of the business workflow, or a named escalation with the remaining gap. No score. Keep both drafts, the actual captures, scope, exact commands, feedback and assistance; describe the change in reasoning, not just correction to the expected wording.

## Readiness evidence

Run `python3 -m unittest discover -s lab -p test_handoff_lab.py -v` in the repository or extracted instructor kit. It checks both stages of both cases on real local sockets using native curl, including the healthy control and refusal. The capture regression `python3 lab/check-handoff-native.py` requires an approved disposable Linux test runner with tcpdump, tshark and its already-authorized capture identity; it checks actual TCP reset and HTTP response fields. Neither test establishes a GUI trial, Security Onion indexing, learner performance or a RangeOS deployment.
