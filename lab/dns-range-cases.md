# DNS range cases (instructor only)

Keep this out of learner materials. It says which fault each case sets and what a real resolver returned for it on the disposable test range. Use it to pick an unfamiliar case for an independent investigation, such as the D2.3 follow-up or D3.3, and to check a learner's evidence after they submit. No score or mastery claim follows from matching it.

The range is built by [`ansible/dns-range.yml`](ansible/dns-range.yml): `ns1` (BIND, authoritative for `corp.test`), a caching resolver (Unbound, which also keeps a rolling port-53 capture analysts can read), and a workstation `ws1` that looks up ordinary names about every 30 seconds. Every case keeps the workstation's background lookups running, so the learner has to find the failure among normal traffic.

Choose the case with `-e nadf_dns_fault=<case>`. Each change restarts the resolver, which empties its cache, its memory of unresponsive servers and any lookups in progress, so a case starts the way a fresh outage would. The capture keeps port 53 and ICMP.

| Case | What is changed | Resolver answer to a workstation | What the resolver host's capture shows |
|---|---|---|---|
| `none` | Nothing | NOERROR with the record for every corp.test name in the zone, NXDOMAIN for names not in it, REFUSED for anything outside corp.test. | Client query and answer; on a cache miss, the resolver's own query to ns1 and ns1's authoritative answer. |
| `auth-down` | BIND stopped on ns1 | SERVFAIL for every corp.test name once the resolver has marked ns1 unresponsive; no reply at all while it is still retrying (the first lookups after the outage, and again whenever it probes ns1). | Resolver queries to ns1, each answered by ICMP "udp port 53 unreachable" from ns1, then SERVFAIL replies to the client. |
| `blocked-path` | The resolver host drops its own DNS traffic to ns1 | The same pattern as `auth-down`: no reply at first, then SERVFAIL. | No resolver queries to ns1 appear at all: they are dropped on the host before the capture sees them. No ICMP. ns1 still answers when the workstation asks it directly. |
| `lame-delegation` | `branch.corp.test` is delegated to a name server address (the workstation's) with no DNS server | NOERROR for most names; no reply, then SERVFAIL, only for names under branch.corp.test. | ns1 answers with a referral for branch; the resolver queries the delegated address, which answers with ICMP port unreachable. |
| `missing-record` | The workstation also looks up a misspelled name, `inventroy.corp.test` | NXDOMAIN for that name, with an SOA in the authority section; all other names fine. | An NXDOMAIN reply that repeats every round, from one workstation. |

Unbound's no-reply periods are long: it backed off to two minutes between probes of an unresponsive server on the test range. A learner who queries during one sees a timeout; a few seconds later, SERVFAIL. Both are correct observations of the same case, and noticing the change is good evidence.

Discriminating checks a strong handoff may propose or run: query ns1 directly (`dig @<ns1> portal.corp.test A`), query the resolver for a name in and outside the failing subtree, compare the resolver's outbound queries in the capture with any reply or ICMP, look for ICMP unreachable, and repeat after a few seconds to see the no-reply-versus-SERVFAIL change. `auth-down` and `blocked-path` look the same from the workstation; only a vantage point near the resolver or ns1, or a direct query to ns1, separates them.

**Tested locally only.** These outcomes were observed on three Ubuntu 24.04 systemd containers (BIND 9.18, Unbound 1.19) with [`ansible/test-dns-range-in-containers.sh`](ansible/test-dns-range-in-containers.sh). Timing and ICMP behaviour can differ on a RangeOS network; repeat the readiness check (`--tags verify`) on the range and adjust this table from what you see there.
