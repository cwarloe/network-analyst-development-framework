# D2.1 — When DNS answers change

A teammate sees two DNS replies for the same name a few seconds apart. The address is different. They ask: **does this establish DNS tampering, and should we escalate on that fact alone?**

Your assignment is to compare actual replies, test an expectation and hand back an evidence-bounded recommendation.

**Time:** about 20–30 minutes, excluding VM deployment. **Requires:** the assigned Windows or Linux analyst VM, Wireshark and the pinned [03-dns.pcap](../assets/pcaps/03-dns.pcap). Your instructor stages the capture in `DNS-Lab` using the [lab setup](../lab/README.md#stage-a-dns-capture-on-a-learner-vm). Prerequisite: [DNS request/reply and record types](03-names-and-expectations.md#a-name-is-not-an-address). This is real packet-tool practice on previously captured traffic, not a live DNS query or a Security Onion import.

## What to look for

When an analyst compares two DNS replies, first make sure the questions are comparable. Then trace each answer record separately. A TTL is a limit on reuse by a cache; it is not a promise that every later reply must return the same address. The packet does not identify the resolver's internal cache instance.

| You will be able to | Evidence in your handoff |
|---|---|
| Compare like-for-like replies | Verified query/reply pairs, query name and type, answer records and times |
| Test a model of DNS behavior | Prediction, observed differences and revised explanation |
| Recommend a next observation | Bounded conclusion and one check that could distinguish plausible explanations |

## 1. Follow a worked example

Open the assigned VM and Wireshark. Open `DNS-Lab/03-dns.pcap` (use the instructor's actual path if different). Apply this **display filter**, not a capture filter:

```text
dns.qry.name == "www.github.com"
```

You should find two queries and their replies. Select frame 1 and expand **Domain Name System**, then match its transaction ID and question to frame 2. Verify that the client and resolver addresses and ports reverse across the request/reply. Repeat for frames 13 and 14. Check the actual packet details; the source capture is fixed, so if these values differ, verify you opened the right file.

Before selecting frame 14, record your prediction: if the same unrefreshed cached record were reused, how might its remaining TTL behave over about five seconds? Would this necessarily be the only possible behavior?

Now expand the **Answers** section in each reply. Inspect each record's owner, type, value and TTL separately.

| Observed answer | Frame 2 | Frame 14 |
|---|---|---|
| Alias | `www.github.com → github.com` | Same |
| CNAME TTL | 3,600 seconds | 1,277 seconds |
| IPv4 address for `github.com` | `140.82.113.3` | `140.82.112.4` |
| A TTL | 60 seconds | 60 seconds |

The two replies occur 5.515311 seconds apart. The unchanged alias and changed address are observations. Refresh, different resolver caches or upstream answer selection are possible explanations. The trace does not tell us which occurred, or whether the change is authorized.

**Worked handoff:** "The same client received two answers to the same A question for www.github.com. Frames 2 and 14 show a stable alias but different addresses and different CNAME TTLs, while the A TTL remains 60 seconds. This does not by itself establish tampering or prove that the traffic was benign. I would not escalate solely on address change. I would seek the resolver's authorized answer/cache history and compare the returned records with the expected service context. No later application connection is established by these DNS packets."

This distinction between an observation and an explanation is the analytical move you will reuse.

## 2. Practice with less help

A dashboard groups all answers for `www.example.com` under one name and labels them as "address changes."

Before opening its packets, predict what you might see if the two queries request different record types. Then filter on the name in Wireshark.

- Pair each request and reply.
- Inspect the question type and each address record. Note the frame numbers.
- Write a two-sentence response explaining whether the dashboard's grouping supports its label.

If you get stuck, use the worked filter with the new name and compare the **Queries** and **Answers** sections. The [Wireshark field primer](wireshark-fields-primer.md) provides optional tool help. Do not run new queries to these public names; the question concerns the assigned recording.

## 3. Deliver an independent finding

A second teammate says, "The TTL for en.wikipedia.org increased between two answers. Someone must have altered the DNS response."

Without copying the worked answer, examine the relevant exchanges in the capture and send a short response to that claim. Do not use the worked or guided name as your case.

Save a brief initial handoff containing:

- Your prediction under the *same unrefreshed cache* assumption, before inspecting the later reply.
- Your actual filter, matching query/reply frames, timestamps or elapsed time, question type and relevant answer records/TTLs for both replies.
- What changed, what did not, and which explanation(s) remain possible. Do not assert a specific resolver node or attack without evidence.
- Your recommendation about escalation on this observation alone, and one specific additional observation that could distinguish the explanations.
- Any help you used.

Submit your first handoff through the approved course method. Then use reviewer feedback to save a revised handoff separately, stating what changed in your reasoning. The instructor guide is withheld until initial submission.

## Later practice

On a different day, ask for an unfamiliar, locally approved capture in which the same name/type is queried repeatedly. Predict and compare the replies without the examples above. Include at least one other observation that changes your judgment. If the assigned capture is already familiar, report it as further practice, not independent transfer.

**Technical notes:** [DNS terminology (RFC 9499)](https://www.rfc-editor.org/rfc/rfc9499.html), [Wireshark DNS display-filter reference](https://www.wireshark.org/docs/dfref/d/dns.html). Capture values were checked against original packet bytes; the installed Wireshark UI, VM delivery and learner trial are still pending. No public lookup is required.
