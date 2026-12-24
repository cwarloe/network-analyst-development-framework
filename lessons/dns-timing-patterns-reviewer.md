# D3.2 reviewer guide — Same count, different behavior

Withhold from the initial [learner task](dns-timing-patterns.md). The exercise uses actual UDP DNS exchanges under ordinary scripted lookup workloads, with deliberately controlled timing. It is not attack emulation, suspicious-domain intelligence, or a production baseline. Counts and gap timing alone cannot establish intent.

## Setup and readiness

Use an approved disposable learner VM with Python 3 and **Wireshark with learner-context loopback capture access**. Stage [dns-failure-lab.py](../lab/dns-failure-lab.py) and [dns-pattern-lab.py](../lab/dns-pattern-lab.py) together via the approved provisioning path. Run the D2.3 fixture and [D3.2 readiness check](../lab/README.md#run-the-dns-timing-pattern-lab) on the assigned high UDP port.

Before assigning, actually capture both workload windows as the learner. Confirm the correct loopback interface (Linux lo or Windows Npcap capture adapter), capture filter `udp port 1053 and host 127.0.0.1`, saved PCAPNG files, DNS Decode As mapping if needed, and matching request/reply filters. Confirm that the time-display format **Seconds Since Previous Displayed Packet** shows gaps for the filtered name in frame order. Verify the learner can save both full captures and submit them. If the actual tool, capture permission, or DNS decoding is unavailable, stop and resolve it; no CSV analysis or imitation of the native tool.

The server should be running; don't snapshot a teacher or learner session with logs or submissions. Restart and recheck after each clean deployment. Keep source schedule and instructor logs out of initial exercise view where supported. Client code is not an assessment security boundary. The learner starts and stops each new capture, saving separate PCAPNG filenames.

## Expected patterns

There are 24 ordinary A queries planned per window, eight per name, and 24 replies when the fixture is ready. Confirm actual packet observations, not just launcher output. Exact capture counts and gaps may vary depending on OS scheduling and capture reliability. A lost/incomplete capture is not a valid comparison.

| Name | Reference, planned | Comparison, planned |
|---|---|---|
| portal | 8 requests, approximately 1 s gaps | 8 requests, approximately 1 s gaps |
| archive | 8 requests, approximately 1 s gaps | 8 requests, approximately 1 s gaps |
| control | 8 requests, approximately 1 s gaps | 8 requests in two clusters of 4, about 0.2 s within a cluster, about 4.4 s between clusters |

The control count stays the same while the timing distribution changes. It is not evidence of tunneling, unauthorized transfer, compromise or a malicious process. There is no additional data payload. All three names are queried from a single loopback client, not three distinct hosts. Equal volume does not imply no change.

If the learner reports an incorrect count, confirm the request-only name and destination-port filter, displayed count, capture completeness and correct file. If gaps are implausible, check sorting, the displayed-packet time format, mixed request/reply frames, mixed names or pinned time references. Compare the full capture and matching responses when investigating discrepancies; do not invent a packet reconstruction.

## Reveal additional operational context

After receiving the initial handoff, supply this **fictional exercise operator note** (not an actual discovery by the learner):

> The control service owner reports that a scheduled maintenance job was changed from individual periodic checks to two batches in the comparison window. The change has not yet been corroborated against process/job telemetry.

Ask how that information changes the learner's working explanation and priority. Identify a confirming observation that could distinguish approved job behavior from another cause (e.g. authorized endpoint process/scheduler evidence for the specific observation time). If useful, provide the actual configured workload source after submission; this verifies how the synthetic traffic was generated, not the truth of a real organizational statement. Server logs can confirm actual received requests, but the learner's analysis should come from the packet capture.

A defensible revision might say the maintenance batching report is compatible with the observation, but requires confirmation before attributing intent. Do not demand identical wording or a specific priority absent adequate evidence.

Review the original captures and initial/revised handoff for reproducibility, actual filters/frame numbers, gap comparison, plausible alternatives, limitations and a specific discriminating next check. Note any help used; no score or proficiency claim. A later unfamiliar indexed DNS investigation in Security Onion requires a separate verified ingest/sensor and operationally meaningful observation window, not a fabricated indexed view of the loopback fixture.

**Validation:** the Linux development host generated and received 48 positive UDP replies across two windows. Instructor-side arrival logs verified the intended timing: control comparison gaps approximately 0.2 s within clusters and 4.4 s between clusters; other gaps approximately 1 s. A stopped fixture causes emit to fail, and the emitter writes no CSVs or other analysis dataset. These are server log checks, not a Wireshark capture test. The actual installed Wireshark capture/decoder, Windows, VM launch, Moodle submission, and Security Onion ingest have not yet been exercised here. Require actual learner-context native-tool preflight before release.
