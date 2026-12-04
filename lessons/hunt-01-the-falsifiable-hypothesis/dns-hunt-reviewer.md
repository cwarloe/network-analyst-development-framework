# Hunt 01 reviewer notes — DNS outcomes

Read after the learner's [first handoff](README.md#work-in-the-console).

## Packet evidence

The committed [03-dns.pcap](../../assets/pcaps/03-dns.pcap) contains 16 frames and eight query/reply pairs. Seven are A queries. All seven corresponding replies have response code 0 (`NOERROR`). Six of the seven have one or more A records in the answer section. The remaining query is a counterexample:

| Evidence | Observed value |
|---|---|
| Request and reply | Frames 11 and 12, `2026-08-19 05:06:32.577490–05:06:32.592323 UTC` |
| Endpoints | Client `192.0.2.2:43139` and resolver `1.1.1.1:53` over UDP |
| DNS transaction | ID `0x17be`, A query for `nonexistent-host-fbc19.example.com` |
| Reply | `NOERROR`, zero answer records, an `example.com` SOA in the authority section |

The reply refutes the claim in this capture. It shows that the resolver responded with no A answer for that query. An NXDOMAIN response uses a different code. A DNS reply that has an A record still leaves application reachability to be checked through connection or application evidence. [RFC 2308 §2.2](https://www.rfc-editor.org/rfc/rfc2308.html#section-2.2)

## Console validation pending

In the authorized 3.4.0 Import lab, keep the case's `import.id` and original time range. Test the search below against the dataset and fields your import shows.

```text
import.id:"<IMPORT_ID>" AND event.dataset:zeek.dns AND dns.query.type_name:A AND dns.response.code_name:NOERROR
```

Compare the returned events with the seven packet-level A transactions. In the row for the counterexample, check `dns.query.name`, `dns.answers.name`, `dns.resolved_ip`, and the available event timestamp and ID. Test whether the row can open the corresponding packets. The event may carry the query time while the decisive packet is the reply. Record the actual indexed fields, count, and pivot result. Treat a missing field as a question about what was indexed and use the packet to establish the answer count.

## Debrief

- If the learner counted all `NOERROR` rows as successful address lookups, ask which field or packet supports the address claim.
- If the learner treated a missing indexed value as proof, ask how a pipeline omission and a reply with an empty answer section could produce the same apparent result in Hunt.
- If the learner reports a broad resolver or network issue, ask which hosts, resolvers, and intervals they actually observed and what evidence a wider conclusion would require.
