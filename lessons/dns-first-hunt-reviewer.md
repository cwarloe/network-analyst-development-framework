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
