# Lesson 06 — When It Breaks

> **Worked debrief.** For an independent attempt in Security Onion, do [Investigation 06](06-application-investigation.md) first. The sections below discuss the results.

## At a glance

- **Part of:** [the course plan](/COURSE.md)
- **Version:** 0.1 — draft
- **Date:** 2026-08-19
- **Capability targets:** OC-4, IR-2, IR-3, IR-5, IR-6
- **Evidence families:** EF-3, EF-4, EF-8
- **Time:** about 3 hours
- **Requires:** [`assets/pcaps/06-failures.pcap`](../assets/pcaps/06-failures.pcap) and [`06-fragmentation.pcap`](../assets/pcaps/06-fragmentation.pcap), and Wireshark or `tshark`. Zeek is useful but optional — its output is reproduced in the text.
- **Assumes:** [Lessons 02 through 05](02-reading-a-conversation.md). You can narrate a conversation, describe expected behavior, and plan what evidence to gather.

<div class="pcap-download-box">
  <div class="pcap-info">
    <span class="pcap-filename">06-failures.pcap</span>
    <span class="pcap-meta">Size: 3.1 KB · 28 packets · 4 failure modes (REJ, S0, 4s delay, RSTR)</span>
  </div>
  <a href="assets/pcaps/06-failures.pcap" download="06-failures.pcap" class="pcap-download-btn">📥 Download Failures PCAP</a>
</div>

<div class="pcap-download-box">
  <div class="pcap-info">
    <span class="pcap-filename">06-fragmentation.pcap</span>
    <span class="pcap-meta">Size: 2.5 KB · 2 packets · Path MTU & non-initial UDP fragment</span>
  </div>
  <a href="assets/pcaps/06-fragmentation.pcap" download="06-fragmentation.pcap" class="pcap-download-btn">📥 Download Frag PCAP</a>
</div>

## Why this lesson exists

This lesson comes before the one about suspicious activity, deliberately, and the reason is worth stating plainly rather than leaving in the course plan.

**A misread firewall change and a covert channel look alike to someone who has only been taught to look for covert channels.** An analyst who has never systematically diagnosed a broken network has no benign explanations available — so every unexplained observation resolves toward the only category they know. That is not caution. It is a shortage of alternatives, and it produces confident, wrong escalations.

So this lesson is about failure. Four connections, one user complaint, four different causes, four different owners. None of them is an attack. Learning to tell them apart is what makes the next lesson honest.

## The situation

In Episode 05 (*Conversations Have Structure*), several Harrowmere departments log tickets with essentially the same symptom: *"It won't connect."* Owen from Network Engineering insists the routing is clean, while application teams blame the core switches. Ethan is tempted to lump all the tickets together as a generic "connectivity outage." Dana stops him: *"Look at the conversation history before you assign a single owner."*

> **The Ticket:** Users report that the finance application "isn't working." Some say it hangs. Some say it errors immediately. One says it is "just slow." The application talks to four backend services. You have a capture of one client's attempts to reach all four.

That spread of descriptions is not users being unhelpful. It is the actual signature of four different faults, arriving as one ticket.

## Start in the log

Reuse the [Investigation 06 import](06-application-investigation.md#investigate-in-hunt) in Hunt. Keep its scope and compare the connection rows with the six records from the prior native Zeek run below. Confirm the actual `event.dataset` value in your import before filtering. Then use the row's tuple or shared UID to verify the sequence in the application rows or packets. Inspect the separate fragmentation capture with Wireshark for the IP reassembly exercise.

```
source.port  destination.ip   destination.port  network.protocol  event.duration  client.bytes  server.bytes  connection.state  connection.history
41001        198.51.100.30    80                —                 0.000011        0             0             REJ               Sr
41002        198.51.100.40    80                http              0.000471        67            441           RSTR              ShADadr
41003        198.51.100.50    80                http              4.000853        95            132           SF                ShADadfF
41000        198.51.100.20    80                —                 4.092267        0             0             S0                S
41000        198.51.100.20    80                —                 2.015977        0             0             S0                S
41000        198.51.100.20    80                —                 —               —             —             S0                S
```

Before reading further, look only at `connection.state` and try to name four different faults. Zeek has already done most of the discrimination for you, and Security Onion carries a second field that spells each one out in plain English — `connection.state_description`, which it adds during ingest and which has no Zeek equivalent:

| `connection.state` | `connection.state_description` |
|---|---|
| `REJ` | Connection attempt rejected |
| `RSTR` | Established, responder aborted |
| `SF` | Normal SYN/FIN completion |
| `S0` | Connection attempt seen, no reply |

Read those four descriptions again. They are the entire lesson, written by the tool, and most analysts never look at that column.

`connection.history` is the same story told letter by letter, in the order things happened. Uppercase is the originator, lowercase the responder:

| History | Read it out |
|---|---|
| `Sr` | Client sent a SYN; server sent a reset. Two packets, and it was over |
| `S` | Client sent a SYN. Nothing came back. That is the whole record |
| `ShADadfF` | SYN, SYN-ACK, ACK, data out, data back, both sides finished. The complete normal life of a connection |
| `ShADadr` | Same beginning — established, data both directions — then `r`, the responder resetting instead of finishing |

`Sr` against `S` is the REJ-versus-S0 distinction spelled out in two characters. The presence or absence of that one lowercase `r` is the entire difference between a host that refused you and a host that never heard you.

## Worked: the two that get confused

`REJ` and `S0` produce the same sentence from a user — *"it won't connect"* — and they are opposites.

**`198.51.100.30` — rejected.** Frames 1 and 2:

```
1   0.000000   192.0.2.10 → 198.51.100.30   41001 → 80 [SYN]
2   0.000011   198.51.100.30 → 192.0.2.10   80 → 41001 [RST, ACK]
```

Eleven microseconds. A packet reached the destination, something there examined it, and **that something answered.** The answer was no, but there was an answer. That tells you the host is up, the path works in both directions, and a specific decision was made — nothing listening on the port, or a firewall configured to reject rather than drop.

**`198.51.100.20` — dropped.** Frames 21 through 28:

```
21   6.002    41000 → 80 [SYN]
22   7.023    41000 → 80 [SYN]   +1.02s   [retransmission]
23   8.047    41000 → 80 [SYN]   +1.02s   [retransmission]
24   9.071    41000 → 80 [SYN]   +1.02s   [retransmission]
25  10.095    41000 → 80 [SYN]   +1.02s   [retransmission]
26  11.119    41000 → 80 [SYN]   +1.02s   [retransmission]
27  13.135    41000 → 80 [SYN]   +2.02s   [retransmission]
28  17.199    41000 → 80 [SYN]   +4.06s   [retransmission]
```

Eight SYNs, eleven seconds, **not one byte back.** The widening gaps are the client's stack backing off, assuming the network is congested and trying to be polite about it. Nothing ever answers.

The discrimination, and it is the most useful single distinction in network troubleshooting:

| | `REJ` | `S0` |
|---|---|---|
| What happened | Something answered | Nothing answered |
| What you know | Host reachable, path bidirectional, decision made | Delivery failed, in one direction or both |
| Where to look | Service and firewall configuration on that host | Routing, firewall DROP rules, the path itself |
| How long the user waits | Instant error | Long hang, then timeout |

**`REJ` proves the path works.** That is a large piece of free information, and it is the one most often thrown away. An analyst who reports "connection failed" for both has destroyed the difference between a configuration problem and a delivery problem.

## The one that gets misattributed

`198.51.100.50` returned `connection.state: SF` — *Normal SYN/FIN completion*. Correct response, clean teardown. And an `event.duration` of **4.0 seconds**, which is why a user called it slow.

Look at where the time went:

```
11   2.0013   [SYN]
12   2.0013   [SYN, ACK]         <- 0.0000s. The path is instant.
13   2.0014   [ACK]
14   2.0016   GET /api/v2/export?page=1     95 bytes
15   2.0016   [ACK]              <- server acknowledges receipt immediately
16   6.0020   HTTP/1.1 200 OK   132 bytes   <- four seconds later
17   6.0020   [ACK]
18   6.0020   [FIN, ACK]
```

**Between frames 15 and 16 there are no packets at all.** Not a retransmission, not a window problem, not a dropped segment. Four seconds of nothing, and then a correct answer.

The network delivered the request in 200 microseconds and acknowledged it in seven. Then the application thought for four seconds.

This is the single most common misattribution in operations. "The network is slow" is a report about an experience, and the experience is real — but the evidence here says the network did its job in under a millisecond. Frame 15 is what proves it: the server's TCP stack acknowledged the request instantly, which means the request arrived, intact, and only then did the delay begin.

Being able to say *"the network delivered this in 0.2 milliseconds and the application took four seconds"* — and point at the frames — is worth more to a troubleshooting bridge than any amount of confident guessing.

## The one that half-worked

`198.51.100.40` returned `RSTR`. Frames 3 through 10:

```
6   1.0006   GET /report/full     67 bytes
8   1.0008   HTTP/1.1 200 OK ... 441 bytes
10  1.0009   [RST, ACK]           <- responder resets
```

A `200 OK` and then a reset. Read the response header in the capture: the server advertised `Content-Length: 5000` and delivered exactly 400 bytes of body — a 441-byte response of which 41 bytes are header — before tearing the connection down.

Two things worth extracting. **A `200 OK` is a promise, not a delivery** — the status line is sent before the body, so a successful status code says nothing about whether the transfer completed. And **truncation is visible if you look for it**: the advertised length and the delivered length disagree, which is checkable evidence rather than a hunch.

## The fifth fault, in a second capture

Open [`assets/pcaps/06-fragmentation.pcap`](../assets/pcaps/06-fragmentation.pcap). Two frames. New to `-T fields`? Watch the two-minute primer first: [Wireshark: pull out the fields you need](wireshark-fields-primer.md).

```
tshark -r assets/pcaps/06-fragmentation.pcap -T fields \
       -e frame.number -e ip.len -e ip.flags.mf -e ip.frag_offset -e ip.id -e udp.dstport
```

```
No.  ip.len  MF  ip.frag_offset  ip.id     udp.dstport
1    1396    1   0               0x5876    —
2    1100    0   172             0x5876    53
```

A single DNS query of 2,448 bytes left a host on a path with a 1,400-byte MTU. The stack split it in two. Both pieces carry the same `ip.id`, the first sets the More Fragments flag, and the second is the tail.

**That offset of 172 is not bytes.** The IP header stores the fragment offset in units of eight bytes, so 172 means the second fragment begins 1,376 bytes into the original datagram. Wireshark's detail pane does the multiplication for you and shows `Fragment Offset: 1376`; `-T fields` hands you the raw header value. Two numbers, same fact, and knowing which one you are looking at is the difference between a correct reassembly check and a confusing one.

Nothing is wrong yet. This is what fragmentation looks like when it works.

### The part that catches people

Look at the `udp.dstport` column. **It is empty on frame 1 and present on frame 2** — which is the opposite of what most people expect, since the UDP header is at the start of the datagram and therefore in the *first* fragment.

The reason is that Wireshark defers the transport and application dissection until it has reassembled the whole datagram, and reassembly completes on the last fragment. So the DNS query is attributed to frame 2. The header really is in frame 1; the *interpretation* lands on frame 2.

Now the consequence. Try filtering this capture the way you would filter for DNS:

```
tshark -r assets/pcaps/06-fragmentation.pcap -Y "udp.port == 53"
```

**One frame of two.**

A non-initial fragment carries no UDP header at all — just IP, then payload bytes. There is no port field in it to match. Any filter, capture rule, firewall policy, or detection that selects traffic by port is structurally blind to every fragment after the first.

That is not a Wireshark quirk. It is why "drop non-initial fragments" is a common firewall policy — a device that cannot see ports in those packets cannot apply port-based policy to them, so the safe default is to discard them. And it is why that policy quietly breaks large DNS: the first fragment arrives, the rest are dropped, reassembly never completes, and **the application sees a timeout rather than an error.**

Reassembly is all-or-nothing. Lose any fragment and the entire datagram is lost, silently, with nothing in any log saying a fragment went missing.

### Why this is the fault worth understanding

Put it next to the four faults in the first capture:

| Fault | What the client experiences | What a log shows |
|---|---|---|
| Refused | Instant error | `connection.state: REJ` |
| Dropped | Long hang | `connection.state: S0`, three times over |
| Reset | Partial data then failure | `connection.state: RSTR` |
| Slow | Works, feels broken | `connection.state: SF`, long `event.duration` |
| **Fragment loss** | **Timeout** | **Nothing. The datagram never existed.** |

The first four leave a trace shaped like the fault. Fragment loss leaves a trace shaped like *nothing happening* — and if your capture filter is port-based, you will not even have the surviving fragment to notice.

This is also the exact failure in the [capstone's transfer case](09-capstone-encrypted-outbound-traffic/feedback-and-transfer.md): DNS responses around 1,680 bytes, a policy that drops non-initial fragments, and no TCP fallback permitted. The capture here is the outbound-query version of the same mechanic; the capstone's is the inbound-response version. If you work the capstone later and that case feels familiar, this is why.

## What the log renders versus what happened

Go back to the connection documents and count the `S0` ones. There are **three**, all from `source.port: 41000`, all to `198.51.100.20`.

There was **one** connection attempt.

Zeek closes a pending connection record after an inactivity period and opens a new one when retransmissions continue, so a single eleven-second SYN sequence is rendered as three documents. Neither Zeek nor the packets are wrong; they are answering different questions.

The consequence is concrete. A detection that counts `connection.state:S0` per host per minute — a completely reasonable thing to build, and easy to build in Kibana — will report three failed attempts where a user made one. Scale that across an outage and the numbers in your incident report are inflated by a factor nobody can reconstruct later.

**A log is a rendering of events under a set of rules, not the events.** Knowing the rules of your own logs is part of knowing your evidence, which is what [lesson 05](05-vantage-point-and-evidence.md) was about.

## Guided Practice with Immediate Feedback — Classify the Four Backends

Before writing your final assessment, stop and commit your diagnostic predictions for all four backend targets. Dana gives Ethan five minutes to fill out this table:

| Target IP | Zeek `conn_state` | User-Reported Symptom | True Causal Domain / Owner | Decisive Frame or Timestamp Proof |
|---|---|---|---|---|
| `198.51.100.30` | | | | |
| `198.51.100.20` | | | | |
| `198.51.100.50` | | | | |
| `198.51.100.40` | | | | |

Write your predictions in your notes before checking the feedback below.

---

### Guided Practice Feedback & Coaching Debrief

Check your predictions against the expert triage matrix:

| Target IP | State | User Symptom | True Owner | Decisive Frame Proof | Novice Trap to Catch |
|---|---|---|---|---|---|
| `198.51.100.30` | `REJ` | *"Immediate connection refused error"* | **Systems / Host Admin** (Service not listening or host firewall) | Frame 2: RST-ACK returned in 11 microseconds. | Routing to Network Engineering. Frame 2 proves the network delivered bidirectionally in under 1ms. |
| `198.51.100.20` | `S0` | *"Application hangs for 15+ seconds, then times out"* | **Network Engineering** (Routing dead-end or firewall silent drop) | Frames 21–28: 8 SYNs sent with exponential backoff; 0 return bytes. | Assuming the server is "busy". Zero bytes returned across 11 seconds indicates delivery failure on the path. |
| `198.51.100.50` | `SF` | *"Application is terribly slow"* | **Application / Database Team** (Slow query / server compute delay) | Frame 15: Server TCP ACK arrives in 0.2ms; Frame 16: HTTP 200 payload delayed by 4.0004s. | Escalating "network latency." The network delivered instantly; the 4-second delay was server-side think time. |
| `198.51.100.40` | `RSTR` | *"Report crashes midway / partial data"* | **Application Developer** (Application crash or buffer abort) | Frame 8: `Content-Length: 5000` advertised; Frame 10: RST-ACK sent after only 400 bytes payload. | Believing HTTP `200 OK` means the request succeeded. The status code preceded an unhandled backend crash. |

> **Dana's Coaching Note:** Notice that of the four backends, **only `198.51.100.20` (S0) is a true network infrastructure issue.** Routing the other three to Network Engineering guarantees days of wasted ping-pong.

---

## Your Work Product (Targeted Practice Application)

Write a **diagnosis of about a page** for the ticket that says "the finance application isn't working."

It must contain:

1. **A statement of what is actually happening**, covering all four backends. One complaint, four faults, named separately.
2. **For each fault: the discriminating evidence.** Not "it looks like a firewall" — the frame numbers and the field that separates this explanation from its nearest alternative.
3. **At least two explanations you considered and rejected**, with what ruled them out. If you rejected nothing, you did not diagnose, you recognized.
4. **A statement about the network's role**, which is not the same for all four. Be precise about which faults are network faults and which are not.
5. **What you cannot determine from this capture**, and which source would settle it.
6. **The `S0` counting problem**, stated in a way a manager reading incident numbers would understand.
7. **The fragmentation capture, treated separately.** State what a port-based capture filter would have left you with, and what you would have concluded from that alone. Then say what you would change about how the evidence was collected — this is [lesson 05](05-vantage-point-and-evidence.md)'s problem arriving with a real example attached.

> **Running Zeek yourself?** `zeek -C -r assets/pcaps/06-failures.pcap` writes `conn.log` with Zeek's names — `id.orig_p`, `conn_state`, `duration` — and **without** `connection.state_description`, which Security Onion adds during ingest. The state codes are the same; the plain-English column only exists after ingest. [The mapping is here](field-names.md).

## Reviewing your own work

- Did you give `REJ` and `S0` different owners? If both went to "the network team," reread the table — one of them is proof the network is working.
- On the four-second delay: did you write "slow response" or did you write "the network delivered in 0.2 ms and the application took 4 s"? Only one of those ends the argument on the bridge.
- Which frame did you cite as proof that the request reached the slow server? If you did not cite frame 15, find it and see why it matters.
- For the `RSTR` case, did you notice the `Content-Length` disagreement, or did you accept the `200 OK`?
- Count your rejected alternatives. Two is the floor, and they should be plausible — rejecting "aliens" is not analysis.
- Did any of your predictions fail? If none did, either you checked before predicting, or your predictions were vague enough to survive anything. Both are worth catching.
- Would your write-up survive one of these faults turning out to be deliberate — a firewall rule someone added on purpose? Nothing here proves intent either way, and your language should reflect that.
- On fragmentation: did you describe it as a network fault, an application fault, or a policy decision? A defensible answer exists for more than one of those, and which you chose says something about how you framed the question.

---

## The 4DX In-The-Flow-of-Work Transfer System

In enterprise operations, the "IT ping-pong game" wastes hundreds of hours every month. A ticket says "network is broken," gets assigned to network engineering, sits for two days, and is returned as "server issue." Tracking the upstream diagnostic lead measure on the desk eliminates this waste.

### 1. Pinned Desk Aid: Triage Before You Escalate (5-Second Matrix)

Pin this to your monitor:

```
┌────────────────────────────────────────────────────────────────────────────────────────┐
│                        TRIAGE BEFORE YOU ESCALATE (5-SECOND CHECK)                     │
├─────────┬───────────────────┬─────────────────────────────────┬───────────────────────┤
│ STATE   │ WHAT HAPPENED     │ WHAT IT PROVES                  │ CAUSAL DOMAIN / OWNER │
├─────────┼───────────────────┼─────────────────────────────────┼───────────────────────┤
│ REJ     │ Instant RST-ACK   │ Path & routing 100% healthy!   │ Systems / Host OS     │
│         │ (< 1ms)           │ Host is up; port is closed.     │ (Service daemon down) │
├─────────┼───────────────────┼─────────────────────────────────┼───────────────────────┤
│ S0      │ Repeated SYNs,    │ Delivery failed. No packets     │ Network Infrastructure│
│         │ zero reply        │ returned.                       │ (Routing, drop rules) │
├─────────┼───────────────────┼─────────────────────────────────┼───────────────────────┤
│ SF      │ Normal handshake, │ Network delivered immediately.  │ App / Database Service│
│ (Slow)  │ long duration     │ Delay is internal server think. │ (Query optimization)  │
├─────────┼───────────────────┼─────────────────────────────────┼───────────────────────┤
│ RSTR    │ 200 OK sent, then │ Truncation. Header promised     │ Application Developer │
│         │ reset abruptly    │ more bytes than delivered.      │ (Unhandled exception) │
├─────────┼───────────────────┼─────────────────────────────────┼───────────────────────┤
│ Silent  │ Queries time out; │ Large UDP split into fragments; │ Security Policy       │
│ Timeout │ no error logged   │ non-initial fragments dropped.  │ (Permit fragments/TCP)│
└─────────┴───────────────────┴─────────────────────────────────┴───────────────────────┘
```

### 2. The Analyst's Daily 4DX Scorecard

```
WEEKLY 4DX SCORECARD — ANALYST: [ ____________ ]  WEEK OF: [ _________ ]

[ WIG / LAG TARGET ]: Zero misrouted outage tickets; < 5 emergency bridge escalations/month.

[ LEAD MEASURE ]: % of reported "outage / slow app" tickets where Connection State and
                 Delta Time were documented BEFORE assigning ticket to any team. (Target: 100%)

  DAY       OUTAGE TICKETS   STATE IDENTIFIED?   DELTA TIME LOGGED?   PROPER OWNER ASSIGNED?
  Mon             [   ]             [   ]                 [   ]                 [   ]
  Tue             [   ]             [   ]                 [   ]                 [   ]
  Wed             [   ]             [   ]                 [   ]                 [   ]
  Thu             [   ]             [   ]                 [   ]                 [   ]
  Fri             [   ]             [   ]                 [   ]                 [   ]

  WEEKLY TRIAGE ACCURACY: [ _____ / _____ ] = [ _____ % ]
```

### 3. The 5-Minute Friday Supervisor Huddle

Every Friday morning:
1. **Review the Scorecard (1 min):** Check total outage tickets triaged vs. connection state verification rate.
2. **Review One Escalation (2 min):** *"On Ticket #4120, the ticket was assigned to the network team for `REJ`. Walk me through the frame timestamps—what proved the network delivered?"* Coach the `REJ` heuristic.
3. **Commitment for Next Week (2 min):** Verify frame 15 ACK times on any ticket claiming "the network is slow."

<div class="bridge-card">
  <div class="bridge-label">Next Step in Curriculum</div>
  <div class="bridge-title">Chapter 07 (Story) — More Than One Explanation</div>
  <p class="bridge-desc">You can now diagnose functional faults with precision. But what happens when anomalous behavior could be either a legitimate operational shortcut or a genuine intrusion? Follow Ethan and Dana as they navigate competing hypotheses.</p>
  <a href="#/narrative/07-more-than-one-explanation" class="bridge-btn">Continue to Chapter 07 →</a>
</div>

## What this lesson does not do

It does not cover packet loss or induced latency. Both need traffic impairment the [capture lab](../lab/README.md) cannot produce without `NET_ADMIN`, and they remain a real gap.

Fragmentation is covered, but only in one direction and only where every fragment survives. A path-MTU-discovery black hole — where the ICMP "fragmentation needed" message is filtered and the sender never learns to send smaller packets — is the related failure this lesson still does not show. It is the nastiest member of this family, because the connection establishes normally and then stalls the moment anything large is sent.

It does not cover routing faults, asymmetric paths, or anything requiring more than one vantage point. [Lesson 05](05-vantage-point-and-evidence.md) explains why one sensor cannot settle those.

Four connections and one fragmented query is a demonstration of five signatures, not a survey of how networks fail.

It does not define proficiency, scoring, or completion. One diagnosis is a single sample.
