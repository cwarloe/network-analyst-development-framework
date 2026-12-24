# D2.3 reviewer guide — DNS failure patterns

Keep this separate from the initial [learner exercise](dns-failure-lab.md). The fixture provides controlled protocol behaviors rather than a production resolver. No score or mastery claim is warranted.

## Instructor setup

On an approved disposable Windows or Linux analyst VM, provide Python 3 and an approved DNS client (Linux dig or Windows nslookup). Stage [dns-failure-lab.py](../lab/dns-failure-lab.py) in an instructor/provisioning location. Start the service using the [lab instructions](../lab/README.md#run-the-controlled-dns-failure-lab). It binds only IPv4 loopback, on UDP 1053 by default, and does not need administrator permissions, change system DNS, transmit to upstream servers or install services. The optional [provisioning-as-code path](../lab/README.md#as-code-on-a-linux-learner-vm) does install it as a loopback-only service, with the source hidden from the learner and a log you can empty before handoff.

Use the verify command in an instructor terminal. Test the exact learner commands in the actual learner identity and keep the instructor console separate from the initial learner view: service logs and source contain the deliberately configured outcomes. Restart after readiness testing if needed so the learner session has its own clean log. A learner session needs the service running, its port, the tools and the exercise, but not the source or expected-results table. If only an approved learner-visible launcher is available, treat the exercise as practice and ask learners not to consult the source before the handoff; do not call the hidden configuration an assessment security boundary. Do not make a reusable snapshot containing learner work or logs. Restore/restart the fixture and confirm readiness again after each fresh deployment. Do not allow network-facing binding or configure the guest's actual DNS to use this fixture.

## Expected evidence

These are intended fault-fixture outcomes, verified in real local UDP exchanges from the Python readiness probe. Output strings in dig or nslookup can differ by tool and version; do not mark a particular wording as required.

| Query | Wire outcome | Interpretation |
|---|---|---|
| portal.training.test. A | RCODE 0, one A: 192.0.2.10, TTL 60 | Requested IPv4 address returned |
| archive.training.test. AAAA | RCODE 0, zero answers, one SOA authority record | NODATA for AAAA in this context |
| archive.training.test. A | RCODE 0, one A: 192.0.2.20, TTL 60 | Same name can return an IPv4 answer |
| missing.training.test. A | RCODE 3, zero answers, one SOA authority record | NXDOMAIN |
| reports.training.test. A | RCODE 2, zero answers | SERVFAIL: server replies but could not complete this request |
| backup.training.test. A | No UDP reply while fixture remains running | No response observed within the chosen wait; reason not established from client evidence alone |
| control.training.test. A | RCODE 0, one A: 192.0.2.30, TTL 60 | Optional additional known positive control, reserved for instructor |
| outside.test. A | RCODE 5 | REFUSED: fixture does not handle unrelated names; not an assigned learner query |

The fixture does not implement recursion, forwarding, TCP, general DNS record types, EDNS negotiation or DNSSEC. It sets no recursion-available bit. A real DNS service may exhibit more complex behavior. The server-side outcome is injected by name, not the result of a real zone outage. Do not claim students diagnosed a real production root cause. The lab develops the specific observation-and-discrimination move.

## Feedback after initial handoff

Ask the learner to explain why SERVFAIL is not synonymous with NXDOMAIN or a timeout. If they call both symptoms an endpoint outage, revisit the working control and the returned SERVFAIL. The control establishes a reply for that control, not that every lookup works. If a client tool retries, inspect actual attempts rather than count retries as independent failures.

For the independent task, reveal the instructor-side log for the learner's actual requests. Match the name/type and actual source port (UTC timestamp); do not fabricate log lines. The fixture purposely receives and drops the backup query without sending a response. Its log records that event; the reports query receives SERVFAIL. In real infrastructure, a suitable server-side log or capture may discriminate server-side nonresponse from a request lost before arrival or a reply lost on return. Here the deliberately selected behavior is directly observable only after revealing the fixture evidence.

Ask the learner to revise the initial claim. A useful next check for SERVFAIL would inspect server-side handling or upstream dependencies if present in a real environment; for the unanswered request, obtain server-side arrival/reply evidence for the specific query. Do not ask the learner to probe unassigned systems or imply the fixture has an upstream service.

Preserve the initial and revised notes. Review whether the learner can reproduce each observation, distinguish response status/data/absence, use the control narrowly, and change the claim in light of later evidence. No scoring or inference of operational proficiency from fixture success alone.

**Validation:** Linux development environment: eight readiness cases passed over actual loopback UDP, exact answer bytes verified using a separately constructed query, duplicate bind refused and readiness failed with the server stopped. The learner's native dig/nslookup, Wireshark loopback capture, Windows runtime, RangeOS and Contabo deployments were not available to exercise. No learner trial; no Security Onion ingest claim. Test these in the authorized target VM before release.
