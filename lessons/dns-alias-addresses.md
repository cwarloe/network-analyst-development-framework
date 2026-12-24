# D1.3 — Which name leads to which address?

An analyst sees several names in one DNS response and assumes the client connected to all of them. You have the DNS packets. Can you defend that conclusion?

**Outcome:** Trace actual CNAME relationships and address records to candidate IP addresses; state what additional evidence would establish a later connection.

**Time:** 20–25 minutes. **Requires:** Wireshark and [03-dns.pcap](../assets/pcaps/03-dns.pcap), after [D1.2](dns-pair-exchange.md).

## Worked example

A CNAME links one DNS name to another; A and AAAA records supply IPv4 and IPv6 addresses respectively. A reply may provide several records. The client does not necessarily issue another question for each name in an answer chain.

Open the capture. Filter:

```text
dns.qry.name == "www.github.com"
```

Select the first reply (frame 2). Expand **Domain Name System → Answers**. For each record, locate the owner/name, type and data. Follow the first record's data to the owner of the next record:

```text
www.github.com -- CNAME --> github.com -- A --> 140.82.113.3
```

The first A question returned an alias and an IPv4 address. These facts do not demonstrate a later application connection. If a new connection actually used that address, the client and candidate destination would be a starting point for searching a separate connection observation. A DNS answer alone supplies neither its application protocol nor its destination service port.

## Guided contrast

Apply a display filter for `www.example.com`. Compare the A and AAAA replies that you paired in D1.2. Inspect each answer's type and data. Write down the candidate addresses for each question type, and explain why the names can be the same even though the answer types differ.

## Independent application

Return to the A reply for `outlook.office365.com` that you matched in D1.2. Without reading the completed chain in any other lesson, expand each actual answer. Construct the chain in a short text sketch or your own diagram with each owner and target, then list all address candidates at its end. Cite the frame and your filter.

A teammate believes that this reply proves the client communicated with all the names and addresses in the answer. Write a short response distinguishing the DNS evidence from a later connection observation. Describe one scoped, authorized search or additional capture that would help test the claim. The assigned capture contains DNS, not the later application traffic.

Submit the chain and handoff. If you have already completed the [ATF CNAME exercise](../atf/dns-cname.md), note the prior exposure; this is reinforcement, not unfamiliar transfer. Keep your first answer for reviewer feedback.

Next: [D2.1 — When DNS answers change](dns-answer-variation.md). The TTLs visible in these packets become relevant when you compare repeated answers.
