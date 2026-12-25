# Reviewer only — More than one explanation

Use with [Episode 11 practice](competing-explanations-lab.md). Keep the fixture source, both answer sets, and operational follow-ups away from learners before their initial attempts. This is an evidence-selection and ranking exercise, not a detection-signature exercise.

## Prepare the three cases

The story uses the committed 07-suspicious.pcap. See [the existing case evidence boundary](07-outbound-reviewer.md#technical-evidence-and-boundaries) and [worked technical debrief](07-when-its-suspicious.md). The written story reports a thirty-day peer search which cannot be reproduced from the bounded PCAP. The separate Investigation 07 reviewer has a different, fictional record about unavailable peer data; do not combine them into a claimed observed history. The story's shared domain relationship is material; neither shared process attribution nor malicious purpose follows from it.

Practice cases A and B are generated from real, harmless, isolated HTTP exchanges using [explanation-lab.py](../lab/explanation-lab.py). They contain only fixed synthetic text, never local file content. The generator uses a literal loopback destination plus HTTP Host header; no external DNS resolution, no actual fleet or endpoint logs, no system changes. The same fixture process generates all requests, but that implementation fact is **not** observable process attribution in the recording.

For an authorized disposable Linux capture runner with Python, curl, tcpdump, tshark and already-approved capture permissions, run the regression from the repository root (or extracted instructor kit):

```bash
python3 lab/check-explanation-native.py --out practice-captures
```

The helper uses the already-authorized noninteractive capture identity on the disposable runner, refuses an existing output directory, chooses an unused local high port for each case, captures and validates the actual HTTP streams, and writes comparison-a.pcap and comparison-b.pcap. If capture elevation is not already approved, stop; use an approved capture workstation or the verified CI artifact instead. Do not change permissions or firewall settings.

Alternatively, capture the same bounded workload manually on the approved loopback interface and assigned high port: run `python3 lab/explanation-lab.py serve --case a --port 18088` in an instructor terminal, start a bounded native capture for TCP port 18088 on loopback, run `python3 lab/explanation-lab.py emit --case a --port 18088` in another terminal, stop and save the capture, then stop the fixture. Repeat separately for B with case b. No learner action is required to generate the scenario. Before release verify six GETs and one POST with the response statuses shown below; use tshark or Wireshark Decode As HTTP for the assigned port. Share A first; hold B until independent practice. No extra output or key is needed by the learner. Provide the actual capture port on request. Record each file's actual original UTC window if using an approved Security Onion import; loopback captures may not be accepted/indexed by the local pipeline, so check before assigning indexed work. No indexing claim is made here.

## Guided case A

Expected native evidence:

| Behavior | Host header | Observed status |
|---|---|---|
| Three GET /check | pulse.diag.training.test | 200 each |
| Three GET /health | heartbeat.ops.training.test | 200 each |
| One POST /report | docs.warehouse.training.test | 202 |

All share a local address and destination port in the capture. Distinct names weaken the hypothesis that the periodic requests and POST are directed to the same named service, but do not establish different processes or separate authorization. The 202 response indicates acceptance for processing at this HTTP interface, not confirmed completion, storage or acceptance of an actual business document. The fixed synthetic payload is not learner evidence of data theft.

After the first attempt, release only the relevant **fictional** operational follow-up: “Service Ownership says a warehouse reporting job and a diagnostic agent may both use the shared gateway, but has no request-to-process or completion record for this excerpt.” This makes distinct legitimate functions credible without proving origin. Ask what evidence would discriminate common initiating process, separate processes or unauthorized use.

If the learner treats the IP as an identity, ask which named requests and actual stream references are related. If they say the different names prove processes differ, ask whether one application could call multiple endpoints. If they infer a completed delivery from 202, ask what server-side completion observation is missing. If they list explanations without a preference, ask what the name evidence changes and what still requires a different source.

## Independent case B

Expected native evidence:

| Behavior | Host header | Observed status |
|---|---|---|
| Three GET /check | sync.facility.training.test | 200 each |
| Three GET /health | heartbeat.maintenance.training.test | 200 each |
| One POST /report | sync.facility.training.test | 403 |

The POST shares the first polling name, not the second. This supports investigating that named group jointly but not a common process, business purpose or authorization. HTTP 403 contradicts the claim that this request returned successful acceptance; it does not prove the byte contents never reached the server, or what happened in a different attempt. A 200 on the polling request does not prove POST permission or completion.

After initial submission, supply this **fictional** response if asked: “The facility team confirms that the named service is approved for check-ins; the report operation requires separately authorized enrollment, and the list for this workstation is not available. There is no request-correlated backend completion or initiating-process record.” The first part supports the approved-check-in explanation. It does not establish an approved report sender or prove malicious use. The appropriate next evidence is a source/process/enrollment check and request-correlated service record; do not declare widespread compromise, successful delivery or closure merely from a name or status.

For both cases first solicit the learner's original reasoning, not a recitation of this key. When requested, offer progressively stronger help: ask which observation differs under the two explanations; offer the actual port or a reference for HTTP stream inspection; finally model a single analogous check without exposing the independent answer. Record assistance as context. Give targeted feedback and request a revised handoff after supplemental evidence. Accept alternative defensible rankings and next steps; no scores or mastery claims.

## Verification

The native regression checks actual packet request methods, Host headers, URI, per-stream HTTP response statuses and expected request counts. A separate local curl test verifies the fixture responses. Neither establishes Security Onion ingestion, Wireshark GUI performance, a learner trial or RangeOS deployment.
