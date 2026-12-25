# Episode 11 — More than one explanation

**Job task:** A shift lead needs to know whether recurring network activity justifies escalation, another check, or closure. Compare plausible mechanisms, predict what would distinguish them, collect the evidence and revise the ranking. The aim is not simply to identify an unusual pattern. It is to find out what would make one explanation more credible than another.

**Outcome:** Given a scoped unfamiliar packet recording and limited operational context, select a high-information check, derive distinct predictions before looking, trace observations to native tool evidence, and revise an evidence-bounded recommendation. Practice targets IR-2–6, OE-5, JU-1–2 and LR-2 in the [capability model](../docs/capability-model.md), with explanation, investigation and revision evidence (EF-3–5, EF-8). Allow roughly 60–75 minutes across the three tasks; not learner-tested pacing.

**Readiness:** Wireshark or native tshark, the supplied story PCAP plus two separately staged practice PCAPs, and a writable notes folder. No live probing, external lookups, containment or service changes. Security Onion can supplement the story walkthrough when the instructor has verified the actual import; the packet workflow stands on its own. Optional [packet field help](wireshark-fields-primer.md).

## 1. Worked example — Ethan's decision

Read [More Than One Explanation](../narrative/07-more-than-one-explanation.md), or follow this complete walkthrough. The morning analyst recommends isolating WS-10 because periodic HTTP connections to 198.51.100.60 are highly regular. Ethan must decide whether that evidence supports the claim and what check would change his recommendation. The narrative depicts a fictional enterprise; [07-suspicious.pcap](../assets/pcaps/07-suspicious.pcap) contains genuine lab-generated network exchanges, not a captured compromise.

### Step 1 — Define competing accounts of the observation

Imagine two credible mechanisms before looking at the whole record:

| Account | Both can explain | Observation that could distinguish them |
|---|---|---|
| Approved telemetry or update agent | Regular HTTP requests and a familiar-looking User-Agent | Requests match a documented service and purpose; independent enrollment and process evidence match this host and time. |
| Unauthorized diagnostic or malicious software | The same regular HTTP requests | Additional named traffic links the polls to a concerning data transfer; the initiating process or enrollment fails an authorized-use check. |

These are not mutually exclusive explanations of all packets. A legitimate updater and a separate unauthorized process could both be active. Timing alone cannot separate them. Write why an endpoint process observation would be especially useful; compare that with what you can actually get from the packet capture.

### Step 2 — Look at the traffic, not just its timer

Open the story PCAP in Wireshark. Set time display to UTC or use relative time consistently. The bounded client-side sample is about 45 seconds; it cannot establish enterprise prevalence. Apply the display filter `http.request`. Expand HTTP request details; note destination IP, request method, Host and URI. Sort by time or use native tshark from the repository root:

```bash
tshark -n -r assets/pcaps/07-suspicious.pcap -Y 'http.request' -T fields -e frame.number -e frame.time_relative -e ip.dst -e http.request.method -e http.host -e http.request.uri
```

The original case documentation records 11 GETs to 198.51.100.60 and 9 to 198.51.100.70. Both repeat regularly. The important difference is not which timer is more exact. Inspect the host and request names: the first names cdn-metrics.example and the other updates.harrowmere-group.example. Inspect the POST to 198.51.100.90 separately; it names cdn-metrics.example. If the HTTP dissector does not show the incomplete upload as a request row, use the display filter `ip.dst == 198.51.100.90 && tcp contains "POST "` and inspect the request header in the packet bytes or TCP stream. Record actual frame and stream numbers from your tools. Do not treat the asserted hostname as verified ownership, authorization or identity.

### Step 3 — Seek the higher-information discriminator

Apply `dns.flags.response == 0 && dns.qry.type == 16` (TXT question type). Open the question names and compare the suffix with the HTTP names. The native read-only command is:

```bash
tshark -n -r assets/pcaps/07-suspicious.pcap -Y 'dns.flags.response == 0 && dns.qry.type == 16' -T fields -e frame.number -e ip.dst -e dns.qry.name
```

The documented capture contains 40 TXT questions directed to 198.51.100.80, with distinct long labels under sync.cdn-metrics.example. The HTTP polling, TXT questions and outbound POST therefore have a **named relationship across flows**, while the second periodic HTTP service does not share that domain in this excerpt. They are different observed behaviors, not three distinct protocols. This observation makes the linked group worth investigating together. It does not establish a common initiating process, common business purpose, covert tunneling, data theft, successful receipt or malicious control.

In Wireshark, open a representative poll and the POST; use their actual TCP stream values to inspect each conversation. For DNS inspect a matching question and reply. Distinguish packets from transactions; the same domain is not a flow join key. A shared name is a useful lead; its authorization and meaning require corroboration.

If using an instructor-verified Security Onion import, follow [the same story investigation's scope and proposed queries](07-outbound-investigation.md#initial-evidence) and [field reference](field-names.md). Use the actual import ID and 2026-08-19 05:50:07–05:50:53 UTC scope, group HTTP by destination and host, expand DNS names, and pivot within a flow using its real UID. Packet evidence is verified independently; the specific Security Onion import/index results are not yet live-verified.

### Step 4 — Rank, recommend, and revise

**Worked initial handoff:** “Within the short WS-10 client-side capture, two regular HTTP destinations occur. Timing is compatible with approved and unauthorized automation. The first polling destination, distinct TXT questions and an outbound POST share the cdn-metrics.example naming relationship across three destinations; the other polling destination is not part of that observed group. This strengthens the case for focused investigation of the linked activity rather than isolating on jitter alone. It does not establish that the host is compromised or that one process generated all three behaviors. Preserve the packet evidence and ask Endpoint Operations for process-to-network attribution, Service Ownership for enrollment and expected traffic, and Network Operations for comparable peer coverage. Reassess urgency if corroboration establishes unauthorized activity or exposure.”

The story later reports a peer search that returns only WS-10. **That enterprise search is supplied narrative evidence, not present in this PCAP.** Even if the peer coverage and comparison were verified, uniqueness would weaken a fleet-wide-agent explanation, not disprove a new pilot or host-specific approved job. A defensible revised recommendation is to prioritize the linked activity, verify scope and authorized process/purpose and communicate remaining risk; containment belongs to the authorized decision owner. Do not invent missing peer logs or import results.

**Carry this move forward:** do not list explanations and stop. Choose a check whose possible outcomes would change their relative support; record the prediction, result, revised ranking and next evidence. If a check fits both explanations equally well, say so and pick a better one.

## 2. Guided practice — a shared gateway (case A)

The service desk report says, “The repeating health traffic and the report submission go to the same gateway; they must be one diagnostic job.” The network lead wants to know whether to investigate the two observations as one incident. You have `comparison-a.pcap` from the instructor: an isolated training recording, not actual enterprise traffic. The lab intentionally uses loopback, so addresses alone are not service identities.

Before opening it, complete the following in your own words:

| Explanation | What would you expect to observe? | What result weakens it? |
|---|---|---|
| The report belongs to the recurring named service. | | |
| A different named service submitted the report. | | |

Start by locating `http.request` and inspecting Host, request URI and method. If the capture uses a nonstandard port, find the responding port in TCP packets and use Analyze → Decode As → HTTP for that port; the instructor can give you the port if needed. Open the individual streams to match requests and responses. For native CLI analysis, adapt the story command to the assigned capture and add `-d tcp.port==PORT,http` using the actual port. Do not contact the captured addresses.

Now compare repeated requests with the report submission. Does the shared IP establish either explanation? Which naming and stream observations change your ranking? What does the response establish about the request, and what does it not establish about its purpose, origin or processing?

Submit a short initial handoff containing your hypotheses, chosen discriminator, exact native filter/frames/streams, updated ranking, confidence basis and specific next evidence request. Ask the reviewer for the relevant operational observation. Preserve your first version and revise after the new information. Guidance is available; the case key is separate.

## 3. Independent transfer — facility reporting (case B)

The operations lead reports that a previously unexamined workstation's apparent automation has sent a report to a shared gateway and says the report was successfully delivered. Another analyst suggests a common approved diagnostic service. Decide which aspects of the report the scoped recording supports, which remain competing explanations, and whether to close or escalate the ticket.

Use only the assigned `comparison-b.pcap` and supplied operational context. Make your own evidence selection, predictions and tool choices. Preserve your initial handoff before requesting additional operational evidence. Then revise the ranking, confidence and recommendation when the reviewer responds. Include the exact scope and references a second analyst needs to reproduce your reasoning. There is no required filter sequence or pre-filled explanation matrix.

If stuck, request a nudge from the [mentor](mentor.md), then a concept or native-tool reference, and only then a more explicit scaffold. Do not open the case key before submitting. Record assistance and any prior exposure; if this capture is familiar, the work is practice rather than unfamiliar transfer.

The reviewer has separately held fictional operational follow-ups; those are not indexed events or packet observations. No scores, capability claims or learner trial results are implied.
