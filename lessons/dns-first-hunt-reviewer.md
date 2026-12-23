# First Hunt — reviewer guide

Read after the learner writes their first note. These observations came from the Wireshark DNS sample imported into Security Onion 3.4.0. Import IDs are assigned by the lab. Use the learner's import ID, absolute time range and row values when reproducing the pivot.

## Prior live checks in Hunt

Use the three scoped searches in [First Hunt](dns-first-hunt.md#follow-one-exchange). The results below are the recorded 3.4.0 run. PCAP from the event menu is an additional check when the question requires packet evidence.

| Check | Observed result |
|---|---|
| DNS event filter plus grouping by `dns.query.name` | 19 `zeek.dns` events. `google.com` and `www.netbsd.org` each counted three. |
| DNS event filter plus `dns.response.code_name:NXDOMAIN`, grouped by name | Six DNS events across five names. `grimm.utelsystems.local` accounted for two. |
| One import-scoped `log.id.uid` search for the later `grimm.utelsystems.local` lookup | Two rows, one `zeek.dns` and one `zeek.conn`. Both showed `192.168.170.56:1711` to `217.13.4.24:53` over UDP at **08:52:25.357 UTC** on March 30, 2005. The DNS row recorded an `A` query and an `NXDOMAIN` response. |

Use the learner's result to decide where to help:

- **Scope.** The response shows that a DNS reply was observed for that exchange. Ask what other clients, times or resolvers the trace would need to cover before making a wider reachability claim.
- **Meaning.** `NXDOMAIN` is a reply that says the requested name does not exist in the resolution context. Ask what evidence would distinguish an invalid name, a resolver configuration issue, or an internal name sent to the wrong resolver. The capture alone does not establish which explanation applies.
- **Correlation.** The two records describe the DNS details and the connection metadata for the same observed exchange. If the learner counted them as two transactions, have them compare the tuple, timestamp and Zeek ID before revising.
- **Search repair.** If the learner saw no events, have them change one variable at a time. Start with the capture time range and import scope, then check the dataset and field spelling. If they found rows but no Basic Metrics charts, use a `groupby` clause and expand Basic Metrics.

Ask for one revised sentence that communicates the result and its limit. For example, the resolver replied to the selected query with `NXDOMAIN`. This establishes a response for that exchange and leaves the cause of the missing name open.

## D2.2 VM-first delivery and review

**Intended evidence:** OE-1–5, with OC-3, IR-1 and CT-1–4 practiced as appropriate. These are capability targets, not a validated proficiency measure. Distinguish a correct explanation, the interpretation of evidence, and independently operating a real tool. Retain the first and revised work and record assistance.

| Objective | Observable performance | When support is available |
| --- | --- | --- |
| Locate indexed evidence for an operational question | Learner opens the assigned console, establishes the import and absolute time scope, and records a reproducible search | Initial login/access instructions and a scoped search demonstration |
| Correlate relevant records | Learner expands an unfamiliar DNS event, identifies its UID, searches across datasets and compares the tuple and timestamps | Complete worked example, then faded guidance on a second event |
| Interpret and communicate the result | Learner distinguishes a response from timeout, identifies the limits of the evidence, proposes a next check and submits a reproducible handoff | Short NXDOMAIN explanation during the task; feedback only after initial independent note |
| Apply the method in a different context | Learner uses an unfamiliar import in a later session, distinguishes an answer from subsequent application connectivity and produces a new handoff | No step-by-step instructions; record any help requested |

**Lab preparation:** In either delivery lane, use an authorized, isolated Security Onion environment with the historical Wireshark DNS sample preimported. Provide learner console access, import result link or scope, appropriate Hunt/PCAP access, approved submission method and a verified reset/cleanup policy. For a generic Contabo lab, supply the approved console link through the local course configuration; do not include server addresses or credentials in portable content. For RangeOS, validate the locally authorized scenario and AU mapping, learner access, provisioning or existing deployment mode, console connection and return-to-lesson behavior. Do not guess scenario IDs or assume Moodle SSO provides RangeOS API access. Keep client configuration entirely in the approved environment.

**Review the independent exercise:** The worked run had six NXDOMAIN events spanning five names, so another name is available in that run. The independent result varies with the learner's selection; do not distribute a fixed UID, port or timestamp as its solution. Re-run the actual submitted searches against the stated scope and compare evidence. Check for correct distinction between event counts and conversations; a response versus absence of a response; and the bounds of the claim. A missing related record requires an explicit limit and a next evidence request, not invented correlation. The comparison is conditional on actual available rows. Note the learner's choices and any help rather than assigning a readiness grade.

**Later transfer:** Select and preflight a distinct, unfamiliar authorized DNS capture, confirming relevant DNS exchanges and availability of the intended related telemetry. Preserve first and revised findings. The repository's 03-dns capture is an optional practice case only if already seen in D1; prior Zeek/packet observations are documented in Lesson 03, and its indexed results are not verified in this build. Check the difference between NOERROR with a requested address, NOERROR without a relevant answer, and evidence of actual subsequent application communication.

**Acceptance checks before packaging/release:** Instructor and test learner can launch/sign in, see the scoped historical data, reproduce the worked UID pivot and locate a distinct independent event, save a first note, receive feedback and save a revision. Confirm a learner can return to Moodle without losing the work. Record live tool use separately from cmi5 launch/complete or any factual checks; a scenario's auto-completion is not proof of investigative performance. Check concurrent learner access and reset behavior if applicable. This revised learning sequence is a draft based on the earlier 3.4.0 live run, not a new live RangeOS/Contabo test or learner trial. The launch mapping and assessment submission integration remain to be verified locally.
