# D1.2 — Which reply belongs to the question?

A dashboard shows two results for one name. Before comparing the results, determine which request each reply answers.

**Outcome:** In Wireshark, associate UDP DNS requests with responses using the endpoint tuple, transaction ID, question and timing, then calculate elapsed response time.

**Time:** 15–25 minutes. **Requires:** Wireshark and the actual [03-dns.pcap](../assets/pcaps/03-dns.pcap), staged on your assigned VM. This is a recording of historical lab lookups; do not repeat the original external queries. If needed, use the [first-look tool primer](wireshark-first-look.md).

## Worked example

Open the capture in Wireshark. Apply:

```text
dns.qry.name == "www.example.com"
```

Select frame 5. In the **Internet Protocol** and **User Datagram Protocol** sections locate the endpoints; under **Domain Name System** find the transaction ID, question and query type. Predict the matching reply's endpoints and ID before selecting frame 6.

| Field | Request (5) | Response (6) |
|---|---|---|
| Endpoints | 192.0.2.2:48078 → 1.1.1.1:53 | 1.1.1.1:53 → 192.0.2.2:48078 |
| Transaction ID | 0xbcb5 | 0xbcb5 |
| Question | www.example.com A | www.example.com A |
| QR | Query | Response |

These are values from the actual recording. Check them on your screen. Set **View → Time Display Format** to **Seconds Since Beginning of Capture**, or expand the Frame section to use arrival times. Subtract the request time from the response time. For frames 5 and 6, the UTC arrival times end in 31.314646 and 31.329106 seconds: 0.014460 seconds, or 14.460 milliseconds. Keep units in your report. Wireshark may also derive a response-time field; compare rather than assume.

The transaction ID alone is not unique across all DNS exchanges. Use it with the reversed endpoints, matching question and plausible timing.

## Guided completion

Keep the same filter. Find the other pair asking for this name. Predict whether the question type matches the worked example. Read the actual request and response and calculate elapsed time. Explain whether comparing both responses without checking the question type would be a fair comparison.

## Independent application

A teammate wants the response latency for the A question `outlook.office365.com`. Choose your own display filter, find the matching frames and show why they belong together. Record the actual frame numbers, endpoint tuple, ID, type, timestamps and elapsed milliseconds. Submit a one-paragraph handoff with your calculation and actual filter. Do not yet attempt to interpret the full answer chain.

If you cannot locate the packets, verify the file and filter rather than inventing missing evidence. A recording with familiar cases is practice; repeat later with a different authorized recording to demonstrate independent transfer.

Next: [D1.3 — Names, aliases and addresses](dns-alias-addresses.md).
