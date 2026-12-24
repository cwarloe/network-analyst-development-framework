# Reviewer only — four layers, one service report

Do not release until the first work product is preserved. Start with [the laboratory setup](../lab/README.md#run-the-layered-service-investigation) and [learner assignment](layered-service-investigation.md). Verify readiness privately first; the fixture source/config is not a learner evidence source.

## Expected observations, not scripted learner answers

| Service | DNS query to local fixture | Explicit-address curl check | Earliest demonstrated barrier / recommended direction |
|---|---|---|---|
| dispatch | NOERROR, A 127.0.0.1 | Verified TLS; HTTP 200; exit 0 | Control succeeds in these two separate tests; OS/application DNS path untested |
| inventory | NXDOMAIN, negative authority | Verified TLS; HTTP 200; exit 0 | Name absent in assigned DNS vantage; investigate DNS publication; direct check does not restore normal access |
| schedule | NOERROR, A 127.0.0.1 | Exit 7, connection refused; SYN then RST/ACK expected on Linux | TCP connection not established; listener/transport owner next; not proof of firewall policy or remote service state |
| billing | NOERROR, A 127.0.0.1 | TCP establishes, TLS handshake begins; curl exit 60 with hostname mismatch, no HTTP status | TLS identity verification failed; investigate configured name/certificate; no insecure retry needed |
| metrics | NOERROR, A 127.0.0.1 | Verified TLS; HTTP 503; curl exit 0 without --fail | HTTP endpoint responds unavailable; application/service dependency owner next; cannot identify backend cause from 503 alone |

Fixture truth: inventory deliberately omitted from the DNS zone; schedule's TCP port is bound but not listening; billing is deliberately omitted from certificate SAN; metrics handler returns 503. This truth is for instructor readiness, not evidence the learner can claim to have independently observed. The fresh certificate contains several SANs and is intentionally self-signed, explicitly trusted only for the test. A wrong-host assertion requires error text or suitable certificate evidence, not merely code 60. Do not require any particular TLS alert frame, version, or frame number. TLS 1.3 hides the certificate from an ordinary capture; curl can still verify it. An HTTP 000 printed by curl is not an HTTP status on the wire.

## Feedback conversation

Inspect each artifact for accurate scope, traceable evidence, reasoning that rules out alternatives and actionable boundaries. These are qualitative review considerations (EF-1–8), not a rubric with scores or pass criteria.

- If the learner assumes positive DNS means a service is available, ask them to compare schedule or metrics with the control.
- If the learner says NXDOMAIN proves the website is offline, ask what the deliberate address override actually tested.
- If the learner treats TLS failure as TCP failure, ask them to locate the established stream and ClientHello before inspecting the curl error.
- If the learner labels 503 a transport failure or exit 0 proof of health, ask which field or terminal line establishes each claim.
- If the learner claims a specific backend root cause, ask for a source that could distinguish that cause from another dependency failure.
- If the learner assumes capture absence proves event absence, ask where the capture ran and whether other paths were observed.

After the initial handoff, release only this follow-up (fictional service desk report, not telemetry):

> A workstation in a different training segment reports that inventory's normal browser access works. The reporting operator used its assigned resolver, not the DNS fixture. No packet evidence has yet been provided.

Ask what the report changes. A good revision narrows the original finding to the observed resolver and test interval, explains that differing resolver views/cache could coexist with the first result, and recommends comparing approved resolver/path observations before claiming a global outage. It should not invalidate actual NXDOMAIN evidence or treat the report as proof of a particular cause. Do not actually contact another segment. Preserve both versions and mark any prompting. A later live transfer case would be stronger evidence than this hypothetical revision; neither is a validated assessment.

## Delivery boundary

The local fixture checks real sockets, certificate validation and statuses. Native tool CI separately exercises dig/curl, tcpdump and tshark; check the run before claiming that evidence. Wireshark GUI access, learner performance, Windows behavior, RangeOS deployment, sensor location and Security Onion ingestion must be separately verified in their intended environment. Never expose the answer key, fixture terminal or verification output in learner-facing cmi5 materials.
