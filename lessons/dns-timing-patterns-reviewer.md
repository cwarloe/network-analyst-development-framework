# D3.2 reviewer guide — Same count, different behavior

Withhold from the initial [learner task](dns-timing-patterns.md). The exercise uses real UDP queries under scripted, ordinary lookup workloads, with deliberately controlled timing. It is not attack emulation, suspicious-domain intelligence, or a production baseline. Counts and gap timing alone cannot establish intent.

## Setup and readiness

Use an approved disposable learner VM with Python 3 and a spreadsheet or approved CSV analysis tool. Stage [dns-failure-lab.py](../lab/dns-failure-lab.py) and [dns-pattern-lab.py](../lab/dns-pattern-lab.py) in the same directory via the approved provisioning path. Run the D2.3 fixture and the [D3.2 readiness check](../lab/README.md#run-the-dns-timing-pattern-lab) on the assigned high UDP port. Verify the learner can write CSV files in their assigned work folder and open them. Do not use a production DNS service, modify the VM's system resolver, or forward to external names. If capturing packet evidence, verify permitted loopback capture and correct decoding before assignment.

The server should be running; don't snapshot a teacher or learner session with logs or submissions. Restart and recheck after each clean deployment. Keep the instructor server log and schedule out of the initial exercise view when possible; client code is not an assessment security boundary. The learner can generate fresh observations with new filenames, not replace the first run.

## Expected patterns

There are 24 ordinary A queries planned per window, eight per name. All should receive a positive A reply when the fixture is ready. Confirm actual observed results, not just the planned schedule. The CSV includes client-side elapsed and UTC start times rather than packet timestamps, and actual reply status.

| Name | Reference, planned | Comparison, planned |
|---|---|---|
| portal | 8 requests, approximately 1 s gaps | 8 requests, approximately 1 s gaps |
| archive | 8 requests, approximately 1 s gaps | 8 requests, approximately 1 s gaps |
| control | 8 requests, approximately 1 s gaps | 8 requests in two clusters of 4, about 0.2 s within a cluster, about 4.4 s between clusters |

The exact actual gap values vary with scheduling and fixture load. The control count is the same; the timing distribution changes. It is not evidence of tunneling, unauthorized transfer, compromise or a malicious process. There is no additional data payload. All three names are queried from a single loopback client, not three distinct hosts. Equal total volume also does not prove there has been no change.

If the learner reports an incorrect count, confirm they filtered the correct name and window. If gaps are negative or nonsensical, look for lexicographic ordering, mixed names or mixed windows. If capture differs from client observations, examine the scope and timestamps, not an invented packet reconstruction. A failed/partial collection is evidence of an incomplete observation, not a valid baseline.

## Reveal the additional operational context

After receiving the initial handoff, supply this **fictional exercise operator note** (not an actual discovery by the learner):

> The control service owner reports that a scheduled maintenance job was changed from individual periodic checks to two batches in the comparison window. The change has not yet been corroborated against process/job telemetry.

Ask how that information changes the learner's working explanation and priority. Have them identify a confirming observation that could distinguish approved job behavior from another cause (e.g. authorized endpoint process/scheduler evidence for the specific observation time). If appropriate, provide the actual configured schedule/source after submission to show exactly how this synthetic workload was generated. This verifies the lab mechanism, not the truth of a real organizational statement.

A defensible revision might say that maintenance batching is compatible with the observation and the owner's report, but should be confirmed through authorized job/process evidence before attributing intent. The learner need not recommend the same priority if another plausible, evidence-bounded rationale is provided. No operational alert rule or claim of compromise is warranted from this fixture alone.

Review the original and revised work for reproducibility, actual gap comparison, alternative explanations, limitations and a specific discriminating next check. Note the learner's use of tools or help; no score or proficiency claim. A later unfamiliar observation over a real operational timescale is required for independent transfer.

**Validation:** Linux local UDP collection: 48 positive responses across two 24-query windows. Control comparison gaps measured approximately 0.2, 0.2, 0.2, 4.4, 0.2, 0.2, 0.2 seconds; other gaps were approximately 1 second. Existing output was refused; stopped-service readiness and incomplete-collection detection failed as intended. Native timing checks exercised; native spreadsheet/Wireshark interaction, Windows execution, VM launch, Moodle submission and Security Onion ingest still pending. The two windows use small synthetic ordinary workloads rather than a measured operational baseline.
