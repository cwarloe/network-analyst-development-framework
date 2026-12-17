# DNS CNAME: reconstruct the transaction

**ATF pilot — DNS-03 (CNAME chains), with DNS-01 (resolver path) and DNS-02 (caching/TTL).** Optional preparation or gap repair for [Lesson 03](../lessons/03-names-and-expectations.md), not another mandatory course. Plan on 10–15 minutes for the evidence exercise and another 15–25 minutes for the real-tool task.

## The analyst's question

A teammate asks: "Our DNS answer contains another domain name. Did the client contact that server, and is the different name a problem?"

The teammate and question are fictional. The packet evidence below comes from NADF's committed [03-dns.pcap](../assets/pcaps/03-dns.pcap), captured from live lookups on 2026-08-19. Addresses and TTLs describe that capture, not current DNS or actual application traffic. No employer data is needed.

Your task is to reconstruct the DNS transaction, trace the alias to its returned address(es), predict what separate connection evidence would be relevant, and explain what the DNS answer cannot establish.

## 1. Worked example: what to expect, what to check

A CNAME is a record linking one DNS name to another. An A record supplies an IPv4 address. A recursive resolver may return both in the answer to an A query; the stub need not perform a separate lookup for every alias in that returned chain. The packet capture near the client does not reveal whether the resolver used cached data or made upstream requests.

If you have the Teach Anything video **DNS CNAME: From Packets to Analyst Evidence**, use it for this worked example and the guided contrast. Pause when asked and save your own answer before resuming. The video is optional; the evidence and explanation below support the same work without it. For a fresh video in an assistant that has the plugin, give it this worked example and the guided-contrast section only (not the independent lab or reviewer answers). Ask for an explanation of one causal mechanism, a step-by-step completed worked example, a pause for an open-ended prediction, then a complete answer. No multiple choice or matching; do not invent logs or packet values.

### Predict from the request

This is a condensed reading of frame 1, not an invented Wireshark screenshot:

```text
Frame 1 — 2026-08-19 05:06:30.479253 UTC
UDP 192.0.2.2:49943 -> 1.1.1.1:53
DNS ID 0x0624; QR=0; question www.github.com; type A
```

The source is the client, the destination is its DNS resolver, and the question asks for an IPv4 address. The predicted matching reply should reverse the IP addresses and ports, preserve the transaction ID and question, and have QR=1 (response). The ID is not globally unique: use the endpoint tuple, question and plausible timing as well.

### Check the reply and follow the records

```text
Frame 2 — 2026-08-19 05:06:30.493676 UTC
UDP 1.1.1.1:53 -> 192.0.2.2:49943
DNS ID 0x0624; QR=1; RCODE=NOERROR; question www.github.com A
```

| Answer owner | Type | TTL at observation (s) | Data |
|---|---|---:|---|
| www.github.com | CNAME | 3600 | github.com |
| github.com | A | 60 | 140.82.113.3 |

The packet matches the prediction. Follow the first record's data to the owner of the second record, then to its address. The alias and address have separate remaining TTLs; a cached address may expire sooner than the alias. TTL does not establish that a client cached or later used a particular answer.

### Translate into the analyst's view

The following is an **expected indexed-field projection** derived from the capture using NADF's [Security Onion field mapping](../lessons/field-names.md). It is not a fresh Elasticsearch export; this capture's live 3.4.0 import is still pending verification.

```text
source.ip: 192.0.2.2
source.port: 49943
destination.ip: 1.1.1.1
destination.port: 53
dns.query.name: www.github.com
dns.query.type_name: A
dns.response.code_name: NOERROR
dns.answers.name: [github.com, 140.82.113.3]
dns.resolved_ip: [140.82.113.3]
dns.ttls: [3600, 60]
```

The originator/responder fields describe the DNS conversation, not the direction of every packet. The answer list need not retain all owner/type relationships; use the packets when the chain matters. If a new application connection uses the returned IP, look for a connection from the client to that IP in a suitable time window. The DNS exchange does not guarantee any connection, transport, destination port, process, or service ownership. This capture contains DNS only.

## 2. Guided contrast — write before looking

This is the next response from the same capture, with the preceding request withheld here.

```text
Frame 4 — 2026-08-19 05:06:30.913930 UTC
UDP 1.1.1.1:53 -> 192.0.2.2:57856
DNS ID 0xdd00; QR=1; RCODE=NOERROR; question en.wikipedia.org A
```

| Answer owner | Type | TTL at observation (s) | Data |
|---|---|---:|---|
| en.wikipedia.org | CNAME | 11342 | dyna.wikimedia.org |
| dyna.wikimedia.org | A | 180 | 208.80.153.224 |

Without opening the capture or the reviewer guide, write:

- the expected preceding request, including exact endpoints, ports, DNS ID, question/type and QR;
- the name-to-name-to-address chain and the two TTLs;
- the source and destination you would check for a subsequent connection, under what assumption, and one important evidence limit.

Save your initial prediction. Then open the [worked contrast answer](dns-cname-reviewer.md#guided-contrast-answer) or resume the video. Compare your prediction with the actual earlier packet, not with a choice list. If you saw the answer first, treat this as a worked example instead, not an independent attempt.

## 3. Independent real-tool task — a more complex lookup

A teammate now wants you to explain the answer to the A query for **outlook.office365.com**. The reply includes more than one type of DNS answer. Do not read the rest of Lesson 03 or the [reviewer guide](dns-cname-reviewer.md) until you have attempted this task; they reveal the records. If you have already studied them or this capture, note the prior exposure; the exercise is practice, not unfamiliar transfer.

**Use Security Onion first, then open the packets to resolve uncertainty.**

1. Import [03-dns.pcap](../assets/pcaps/03-dns.pcap) into your authorized isolated Security Onion Import lab. Use the [import and scope guide](../lessons/security-onion-groupby-primer.md#import-and-recover-the-scope) if needed. Retain the import's `import.id` and the original absolute time window **2026-08-19 05:06:30–05:06:37 UTC**. If there are no results, check this scope and the dataset before changing your hypothesis. A prior 3.4.0 worked import exists for the separate [First Hunt sample](../lessons/dns-first-hunt.md), not this file.
2. In Hunt, start with the import-only scope, then narrow to the DNS name. A candidate query based on the documented field mapping is:

   ```text
   import.id:"<IMPORT_ID>" AND event.dataset:zeek.dns AND dns.query.name:"outlook.office365.com"
   ```

   Use the learner's actual result, not a promised event count. Inspect the event and record its timestamp, `source.ip`, `source.port`, `destination.ip`, `destination.port`, `dns.query.name`, `dns.query.type_name`, `dns.response.code_name`, `dns.answers.name`, `dns.resolved_ip` and `dns.ttls` where available. Before opening the packet, predict the request and reply tuple and what you expect the full answer chain to contain. Make clear where the indexed row cannot establish record owner/type or exact TTL associations.

3. Record `log.id.uid` if available; pivot to matching events with the same import scope and UID. A related DNS connection record is evidence about the resolver exchange, not a separate HTTPS connection. Pivot to PCAP on an eligible event or open the original capture in Wireshark. Filter on `dns.qry.name == "outlook.office365.com"`; inspect both DNS packets and the answer records. If you lack a Security Onion lab, use Wireshark on the original file, but note that the indexed-evidence portion was not performed. The [field primer](../lessons/wireshark-fields-primer.md) can help with tool operation.

### Write a short handoff for the teammate

Keep your first note, even if you later change it.

- Identify the request and matching response (frame numbers or timestamps, endpoint tuple, transaction ID and query type). Explain how you matched the packets.
- Draw or list the complete observed CNAME chain, the final owner's A records and the TTL associated with each record. Separate names from IPs.
- State whether this capture establishes a subsequent application connection. If the teammate wants to know whether the client later connected using an answer, specify the search you would perform against broader connection or packet evidence, including source, candidate destinations, relevant time window and what would remain uncertain. Do not infer the destination port from the name alone.
- Explain why a different canonical name or several addresses are not by themselves evidence of malicious behavior. Identify an additional observation needed before making a claim about authorization or ownership.
- Attach or cite your actual evidence and distinguish it from expectations and unavailable fields.

Only after preserving your initial handoff, use the [mentor and worked answer](dns-cname-reviewer.md#independent-lab-expected-evidence). Revise any material claim in a second note and say which evidence or feedback changed it. No score; one exercise neither demonstrates workplace competence nor establishes learning transfer.

## 4. Continue with genuine work

Use [Lesson 03 — Names and Expectations](../lessons/03-names-and-expectations.md) for the broader DNS baseline, or [ATF gap repair](gap-repair.md) if a field or mechanism is still unclear. For a later, unfamiliar lookup, ask a mentor for a different authorized capture rather than reusing answers you now know.
