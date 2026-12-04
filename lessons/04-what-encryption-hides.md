# Lesson 04 — What Encryption Hides

## At a glance

- **Part of:** [the course plan](/COURSE.md)
- **Version:** 0.1 — draft
- **Date:** 2026-08-19
- **Capability targets:** OC-2, OE-4
- **Evidence families:** EF-2, EF-5
- **Time:** about 2 hours
- **Requires:** [`assets/pcaps/04-tls.pcap`](../assets/pcaps/04-tls.pcap), an authorized Security Onion Import lab, and Wireshark or `tshark` for packet inspection.
- **Assumes:** [Lessons 02 and 03](02-reading-a-conversation.md). You can narrate a conversation and describe expected behavior.

<div class="pcap-download-box">
  <div class="pcap-info">
    <span class="pcap-filename">04-tls.pcap</span>
    <span class="pcap-meta">Size: 7.9 KB · 38 packets · TLS 1.2 vs TLS 1.3 comparisons</span>
  </div>
  <a href="assets/pcaps/04-tls.pcap" download="04-tls.pcap" class="pcap-download-btn">📥 Download PCAP</a>
</div>

## Open the capture in Security Onion

[Import this capture on its own](security-onion-groupby-primer.md#import-and-recover-the-scope). Keep its `import.id` filter and use the original range **2026-08-22 20:58:25–20:58:26 UTC** if you need to set it manually. In Hunt, look for `zeek.ssl` under `event.dataset` using the values returned by your import. Compare the two TLS rows for server name, version and certificate fields. Use the row UID to connect TLS and connection summaries. Inspect the handshake via **PCAP** and Wireshark when you need the selected version or visible handshake fields.

Live 3.4.0 ingestion for this capture is pending verification. Use the worked values below to compare with what you observe, and keep packet and indexed evidence distinct.

## Why this lesson exists

Most of the traffic you will ever look at is encrypted, and the honest response to that is neither despair nor pretending otherwise. It is knowing exactly where the line falls.

There is a specific failure this lesson is built to prevent. An analyst learns which fields are visible in TLS, builds a working picture around them, and then those fields quietly stop being visible — not because of an attacker, but because a server operator upgraded a protocol version. The picture keeps returning results. It is just answering a different question than the analyst thinks it is.

This capture contains that exact situation, from a client that behaved identically both times. In Episode 06 (*What Encryption Leaves Behind*), Ethan stares at an encrypted outbound flow to Leah Moreno's file service, feeling his visual certainty collapse. Dana asks him what each source can actually establish, while Cal warns him: *"That's what the field says the pipeline produced. That's not the same as what the packet contained."*

## The capture

Two TLS connections, generated live by [`lab/generate-captures.py`](../lab/generate-captures.py). The same client, the same request, the same certificate, the same offered protocol versions — to two servers that answered differently.

**You have read this conversation before.** Stream 0 goes to `198.51.100.20` from `192.0.2.10`, and those are the same two hosts, running the same service, that you narrated end to end in [lesson 02](02-reading-a-conversation.md) — the same `GET /api/v2/export?page=1` from the same client to the same file service. The only thing that changed is that it is now on port 443 instead of port 80. Watch how much of what you could say then survives.

**One thing to be clear about before you start.** That the two servers present the *same certificate* is something the lab knows because the lab configured it. It is not something this capture shows, and by the end of the lesson you will be able to say exactly why. Where the text below states it as fact, it is stating the lab's ground truth. Keeping that separate from what the evidence supports is the habit [lesson 01](01-what-the-analyst-is-for.md) started building, and this lesson is where it gets uncomfortable.

New to pulling fields out of a capture? Watch the two-minute primer first: [Wireshark: pull out the fields you need](wireshark-fields-primer.md).

```
tshark -r assets/pcaps/04-tls.pcap -Y tls -T fields \
       -e frame.number -e tcp.stream -e ip.dst -e tls.handshake.type -e tls.record.length
```

That gives you a thirteen-row map of every TLS record in the file. Stream 0 goes to `198.51.100.20`. Stream 1 goes to `198.51.100.30`.

Now confirm the client did the same thing both times. The offered protocol versions live in an extension, so ask for that field by name:

```
tshark -r assets/pcaps/04-tls.pcap -Y "tls.handshake.type==1" -T fields \
       -e frame.number -e ip.dst -e tls.handshake.extensions.supported_version
```

```
4    198.51.100.20    0x0304,0x0303
18   198.51.100.30    0x0304,0x0303
```

Identical offers. `0x0304` is TLS 1.3, `0x0303` is TLS 1.2, and the client offered both to both servers. **Whatever differs from here is the server's decision, not the client's.** Hold onto that.

## Connection one: TLS 1.2 (Demonstration)

The server at `198.51.100.20` chose `0x0303` and cipher `0xc030`. Frame 6 carries four handshake messages in the clear:

```
frame 6   ServerHello        65 bytes
          Certificate      1048 bytes
          ServerKeyExchange 300 bytes
          ServerHelloDone     4 bytes
```

That 1048-byte certificate is readable. Open frame 6 in Wireshark, or:

```
tshark -r assets/pcaps/04-tls.pcap -Y "tls.handshake.type==11" -V
```

```
issuer:  C=US, ST=Oregon, L=Portland, O=Harrowmere Equipment Group, CN=files.harrowmere-group.example
subject: C=US, ST=Oregon, L=Portland, O=Harrowmere Equipment Group, CN=files.harrowmere-group.example
notBefore: 2026-08-22 20:58:22 UTC
notAfter:  2027-08-22 20:58:22 UTC
```

(The validity window reflects the moment the lab generated this certificate. Regenerate the capture and it moves — see [the lab README](../lab/README.md).)

Read the issuer and the subject again. **They are the same.** This certificate is self-signed — no certificate authority vouches for it, the server is asserting its own identity, and the assertion is valid for exactly one year from the moment it was created.

Whether that matters depends entirely on context you do not have here. On a lab appliance it is unremarkable. On a service handling finance exports it is worth a question. Either way it is a **fact you can observe from a network sensor without decrypting anything**, and that is the point.

Against that, what stays hidden. Frames 10 and 11:

```
frame 10   Application Data   130 bytes
frame 11   Application Data   132 bytes
```

`Application Data` is TLS record type 23, and its contents are opaque. In [lesson 02](02-reading-a-conversation.md) — same client, same server, same request — you read `GET /api/v2/export?page=1` off the wire, and read back a 90-byte JSON summary describing 1,284 rows. Here you get two numbers: 130 bytes out, 132 bytes back. The request and the response happened; what they said is gone.

Nothing about the conversation changed. Your vantage point on it did.

## Guided Practice with Immediate Feedback — Predict the Second Connection

Stop before you read on. Stream 1 is the same client making the same request to a server holding the same certificate, and the only difference is that this server chose TLS 1.3.

Dana sets this exercise for Ethan before touching Stream 1. For each of these seven attributes, predict whether it **survives** or is **gone**, and write one line of reasoning based strictly on *when in the handshake the message is transmitted* (before or after key derivation):

| Handshake Attribute | Your Prediction (Survives / Gone) | Your Protocol Reasoning |
|---|---|---|
| 1. Destination IP and TCP port | | |
| 2. Total bytes transferred and packet delta timing | | |
| 3. Requested host name (SNI) | | |
| 4. Negotiated cipher suite | | |
| 5. Server certificate Subject and Issuer | | |
| 6. Server certificate SHA-256 fingerprint | | |
| 7. *That a certificate was sent at all* | | |

Take two minutes to commit your answers on paper or in your notes.

---

### Guided Practice Feedback & Coaching Debrief

Check your predictions against the protocol reality:

| Handshake Attribute | Reality | Protocol Mechanism | Novice Trap to Catch |
|---|---|---|---|
| **1. Destination IP / port** | **Survives** | IP and TCP headers wrap the outer encrypted records in cleartext. | Thinking encryption blinds the network layer. Layer 3/4 headers remain 100% visible. |
| **2. Byte counts & timing** | **Survives** | Packet lengths and inter-arrival arrival timestamps are observable on the wire. | Assuming metadata is hidden. Traffic flow analysis relies entirely on surviving sizes. |
| **3. Server Name (SNI)** | **Survives** | Sent in `ClientHello` (Extension 0) *before* any cryptographic keys are established. | Assuming "TLS hides hostnames." Cleartext SNI leaks the target unless Encrypted Client Hello (ECH) is deployed. |
| **4. Negotiated cipher** | **Survives** | Sent in cleartext `ServerHello` so the client knows which algorithm to use. | Believing cipher negotiation is private. The agreed suite is in the open. |
| **5. Certificate Subject / Issuer** | **Gone** | Transmitted *after* Diffie-Hellman key exchange; encapsulated inside encrypted records. | Assuming certificates are always visible on the wire. In TLS 1.3, they are fully encrypted. |
| **6. Certificate Fingerprint** | **Gone** | Requires inspecting the cleartext DER bytes of the certificate. If cert is hidden, hash cannot be computed. | Expecting Zeek or SIEM to calculate SHA-256 hashes on TLS 1.3 streams without MITM decryption. |
| **7. That a cert was sent at all** | **Gone (Unobservable)** | Handshake messages after ServerHello are packed into opaque Type 23 records. | Conflating *"it didn't happen"* with *"I cannot see it happen."* The cert is sent, but indistinguishable from app data. |

> **Dana's Coaching Note:** If you missed row 7, note why: you knew the server *must* authenticate, so you assumed the sensor could *verify* authentication took place. On the wire in TLS 1.3, server identity presentation and HTTP transaction look identical: both are just opaque Type 23 records.

---

## Connection two: TLS 1.3

Same client, same certificate on the server, same offer. The server at `198.51.100.30` chose TLS 1.3 and cipher `0x1302`.

**Check the version field before you trust it.** Ask tshark for `tls.handshake.version` on this ServerHello and it says `0x0303` — TLS 1.2 — which is not what the server chose:

```
tshark -r assets/pcaps/04-tls.pcap -Y "tls.handshake.type==2" -T fields \
       -e frame.number -e tls.handshake.version -e tls.handshake.extensions.supported_version
```

```
6     0x0303
20    0x0303    0x0304
```

TLS 1.3 freezes the legacy version field at `0x0303` so that middleboxes which only understand 1.2 will pass the connection through, and announces the real version in the supported_versions extension instead. A dashboard built on `tls.handshake.version` will report this connection as TLS 1.2 forever. The field is not broken and nobody is lying to you — it means something other than what its name suggests, which is a thing you will meet again. Frame 18 is a ClientHello that looks like frame 4. Then frame 20:

```
frame 20   ServerHello                    122 bytes
           ChangeCipherSpec                 1 byte
           Application Data                23 bytes
           Application Data              1068 bytes
           Application Data               281 bytes
           Application Data                69 bytes
```

Count the handshake message types. There is a ServerHello, one ChangeCipherSpec sent purely for compatibility with middleboxes, and after that there is nothing but opaque records.

Confirm it directly:

```
$ tshark -r assets/pcaps/04-tls.pcap -Y "tcp.stream==0 && tls.handshake.type==11" | wc -l
1
$ tshark -r assets/pcaps/04-tls.pcap -Y "tcp.stream==1 && tls.handshake.type==11" | wc -l
0
```

**The certificate is gone.** It is still being sent — it is inside that 1068-byte record — but from TLS 1.3 onward everything after the ServerHello is encrypted, including the server's identity. The self-signed certificate you found so easily in stream 0 is present, unchanged, and completely invisible in stream 1.

Nothing was attacked. Nobody hid anything from you deliberately. A server chose a newer protocol version, which is the correct and recommended thing for it to do, and a category of evidence you were relying on ceased to exist.

## The same two connections, in Security Onion

Compare your expanded Hunt rows with these worked examples from prior Zeek output. The indexed fields you see depend on the import pipeline.

Two documents with `event.dataset:zeek.ssl`, one per connection:

```
destination.ip     198.51.100.20                             198.51.100.30
ssl.version        TLSv12                                    TLSv13
ssl.cipher         TLS_ECDHE_RSA_WITH_AES_256_GCM_SHA384     TLS_AES_256_GCM_SHA384
ssl.curve          x25519                                    x25519
ssl.server_name    files.harrowmere-group.example            files.harrowmere-group.example
ssl.established    true                                      true
tls.server.hash.sha256   84d7bb42d18bb8765850293d28c4dac0…   —
```

Read the last field. For the TLS 1.2 connection, Security Onion has a certificate fingerprint. For the TLS 1.3 connection it has nothing. Not false. **Absent.** There was no certificate visible to fingerprint.

Then count documents by dataset:

```
event.dataset:zeek.conn     2 documents
event.dataset:zeek.ssl      2 documents
event.dataset:zeek.x509     1 document
```

`x509` is where certificate detail lives — subject, issuer, validity, key length, whether the certificate is a CA. It is what almost every certificate-based detection and dashboard is built on. Two TLS connections went past the sensor, both presenting the same certificate, and **one of them produced a document**:

```
x509.certificate.subject          CN=files.harrowmere-group.example,O=Harrowmere Equipment Group,L=Portland,ST=Oregon,C=US
x509.certificate.issuer           CN=files.harrowmere-group.example,O=Harrowmere Equipment Group,L=Portland,ST=Oregon,C=US
x509.certificate.key.algorithm    rsaEncryption
x509.certificate.key.length       2048
x509.san_dns                      files.harrowmere-group.example
x509.basic_constraints.ca         true
hash.sha256                       84d7bb42d18bb8765850293d28c4dac0…
```

Subject equals issuer, right there in a searchable field. Anyone hunting self-signed certificates finds this in one query: `x509.certificate.subject:x509.certificate.issuer` in spirit, or more practically a scripted comparison over the index.

And finds nothing at all for `198.51.100.30`, which is presenting the identical certificate.

This is the practical shape of the problem. It is not that TLS 1.3 makes analysis impossible. It is that **an entire data source silently thins out**, while every query you run against it keeps returning confident, correct, incomplete results. `conn` still has both connections. `ssl` still has both. `x509` has half of what you would expect, and nothing anywhere reports a gap.

### A smaller version of the same problem, one layer up

Zeek writes a field called `sni_matches_cert` in `ssl.log` — its own check of whether the requested hostname matched the certificate presented. Useful, and for our TLS 1.2 connection it says `T`.

**Security Onion's ingest pipeline does not carry that field.** It is not renamed, it is dropped. So it does not exist in Elasticsearch and you cannot search or alert on it, no matter what Zeek observed.

That is worth sitting with, because it is the lesson's own argument arriving from an unexpected direction. Encryption removed the certificate from the wire. **The pipeline removed a field from the index.** Neither was an attack, both narrowed what you can ask, and only one of them is even visible from inside the SIEM.

> **Running Zeek yourself?** `zeek -C -r assets/pcaps/04-tls.pcap` writes `ssl.log` and `x509.log` with Zeek's names — `version`, `cipher`, `server_name`, `cert_chain_fps`, `certificate.subject` — and it *will* include `sni_matches_cert`, because nothing has dropped it yet. [The mapping is here](field-names.md).

## What survives

Get your seven predictions out. This section and the one above it settle all of them, and the row most people get wrong is the last one — *that a certificate was sent at all*. It was. It is inside that 1068-byte record. What you have lost is not the certificate; it is your ability to observe that the certificate exists. Those are different failures and they call for different responses.

Not nothing. Compare the two ClientHellos:

```
frame 4    server_name: files.harrowmere-group.example     (ssl.server_name)
frame 18   server_name: files.harrowmere-group.example     (ssl.server_name)
```

**SNI is in the clear in both.** The client has to tell the server which host it wants before encryption is negotiated, so the hostname leaks in TLS 1.3 exactly as it did in TLS 1.2. Encrypted Client Hello exists to close this and is not in use here.

So from a sensor watching stream 1, with no decryption, you can still state:

- which host was requested, by name
- when, and for how long
- how many bytes travelled in each direction, and in what pattern
- that TLS 1.3 was negotiated, and which cipher
- the characteristics of the client's hello — its version list, extension ordering, cipher preferences — which fingerprint the client software

And you cannot state:

- what was requested or returned
- who the server claimed to be
- whether the certificate was valid, expired, or self-signed
- whether the response was a success or an error

The last one deserves emphasis. In lesson 02 you distinguished a 200 from a 403 inside an otherwise identical conversation. In stream 1 you cannot. A successful export and a refused one look the same from here, separable only by size and timing — which is inference, not observation.

## Your work product

Write **one page** assessing the two connections in this capture, for a reader who has not seen it.

Structure it in three parts, and keep them genuinely separate:

**1. What you observed.** Both streams. Facts only, each traceable to a frame.

**2. What you can reasonably infer, and on what basis.** Inference is allowed here — it is most of the job — but each one carries its evidence and its confidence. "Probably the same service" is fine if you say why and how sure.

**3. What cannot be determined from this capture, and what would be needed to determine it.** This is the section being assessed. For each item, name the source that would answer it. "Endpoint telemetry on the server would identify the process" is an answer. "More data" is not.

Address all of these inside that structure:

1. You have been told both connections carry the same certificate. **Prove it from the capture, or explain precisely why you cannot.** Then say what a reader of your assessment should conclude about any other claim you make that rests on the same kind of evidence.
2. A colleague says stream 1 is more suspicious than stream 0, because "we can't see anything in it." Respond.
3. The certificate in stream 0 is self-signed. State what that does and does not tell you, and what you would want to know before treating it as a finding.
4. Your organization has a detection that alerts on self-signed certificates, built on `event.dataset:zeek.x509`. Describe exactly what it does against this capture — how many of the two connections it evaluates, and what it reports. Then describe what happens to it as the estate moves to TLS 1.3, and say what you would monitor to notice that happening.
5. Stream 0 has 130 and 132 bytes of application data; stream 1's opaque records are 1068, 281 and 69 bytes. Can you conclude the requests differed? Justify carefully.
6. Name the one field that leaks the destination hostname in both streams, say why it must, and say what would remove it.

## The habit this is building

Lesson 05 is about choosing evidence sources, and this lesson is the argument for why that is a skill rather than a preference.

Your visibility is not a property of your sensors. It is a property of **other people's configuration choices**, changing continuously, without notification, made for good reasons that have nothing to do with you. A TLS version upgrade is a security improvement and a monitoring regression at the same time, and both are true.

The analyst who says "we have full packet capture, so we can see everything" has confused *having the packets* with *being able to read them*. You have every byte of stream 1. You cannot tell who the server said it was.

## Reviewing your own work

- Count the sentences in your "cannot determine" section. If it is shorter than your observation section, you have probably under-declared. This capture hides more than it shows.
- Did you state anywhere that stream 1 is encrypted and stream 0 is not? Both are fully encrypted. If you wrote that, work out where the idea came from — it is a common and expensive confusion.
- On question 2, did you actually answer it, or did you agree with your colleague? Reduced visibility is not evidence of wrongdoing. If it were, every well-configured server on the internet would be suspicious.
- On question 4, did you describe the detection as *broken*? It is not broken. It runs, it produces no false positives, and its coverage silently shrinks toward zero. That is worse than broken, because broken things get noticed.
- On question 5, did you distinguish what the byte counts *permit* you to say from what they *establish*? The two connections did carry different-sized handshakes, which is not the same as different requests.
- Would a reader of your assessment know which parts they could act on and which parts they could not?

---

## The 4DX In-The-Flow-of-Work Transfer System

In a production SOC, analysts constantly face encrypted streams and either overclaim (*"We have a PCAP so we know what they downloaded"*) or panic (*"It's encrypted so it's a covert threat"*). Without daily scorecard accountability, analysts fail to declare visibility boundaries in incident escalations.

### 1. Pinned Desk Aid: The TLS Visibility Boundary Matrix

Pin this to your monitor:

```
┌────────────────────────────────────────────────────────────────────────────────────────┐
│                        TLS VISIBILITY BOUNDARY (BEFORE YOU REPORT)                     │
├─────────────────────┬─────────────────────────────────┬────────────────────────────────┤
│ PROTOCOL VERSION    │ WHAT YOU CAN SEE (OBSERVABLE)   │ WHAT IS BLIND (REQUIRES EDR)   │
├─────────────────────┼─────────────────────────────────┼────────────────────────────────┤
│ TLS 1.2             │ • Destination SNI (cleartext)   │ • Application payload / URLs   │
│                     │ • Certificate Subject & Issuer  │ • Response status codes        │
│                     │ • Handshake ciphers & timing    │ • File contents / actual bytes │
├─────────────────────┼─────────────────────────────────┼────────────────────────────────┤
│ TLS 1.3             │ • Destination SNI (cleartext)   │ • Application payload / URLs   │
│                     │ • Negotiated cipher suite       │ • Server Certificate Subject   │
│                     │ • Packet sizes & delta timing   │ • Validity / Self-signed status│
├─────────────────────┴─────────────────────────────────┴────────────────────────────────┤
│ RULE: Under TLS 1.3, never claim certificate validity from network sensor data alone. │
└────────────────────────────────────────────────────────────────────────────────────────┘
```

### 2. The Analyst's Daily 4DX Scorecard

```
WEEKLY 4DX SCORECARD — ANALYST: [ ____________ ]  WEEK OF: [ _________ ]

[ WIG / LAG TARGET ]: Zero overclaimed triage reports; 100% boundary declaration.

[ LEAD MEASURE ]: % of encrypted traffic incident notes where "What Cannot Be Determined"
                 and the corresponding required telemetry source (e.g. EDR) were declared.
                 (Target: 100%)

  DAY       ENCRYPTED TICKETS   BOUNDARY EXPLICIT?   REQUIRED TELEMETRY NAMED?
  Mon              [   ]               [   ]                    [   ]
  Tue              [   ]               [   ]                    [   ]
  Wed              [   ]               [   ]                    [   ]
  Thu              [   ]               [   ]                    [   ]
  Fri              [   ]               [   ]                    [   ]

  WEEKLY BOUNDARY COMPLIANCE: [ _____ / _____ ] = [ _____ % ]
```

### 3. The 5-Minute Friday Supervisor Huddle

Every Friday morning:
1. **Review the Scorecard (1 min):** Check total encrypted tickets triaged vs. boundary declaration rate.
2. **Review One Escalation (2 min):** *"On Ticket #4105, you assessed a TLS 1.3 connection. Did your report declare that the certificate and HTTP response code were unobservable from the PCAP?"* Coach the boundary.
3. **Commitment for Next Week (2 min):** Ensure every TLS 1.3 ticket specifies the exact endpoint log needed to verify the application transaction.

<div class="bridge-card">
  <div class="bridge-label">Next Step in Curriculum</div>
  <div class="bridge-title">Chapter 05 (Story) — Where Are You Standing?</div>
  <p class="bridge-desc">You now recognize the boundaries of encrypted traffic. But where your sensor sits changes what you can see just as much as encryption does. Follow Ethan and Dana as they discover how vantage point dictates evidence.</p>
  <a href="#/narrative/05-where-are-you-standing" class="bridge-btn">Continue to Chapter 05 →</a>
</div>

## What this lesson does not do

It does not cover decryption, TLS interception, or key logging — all of which change this picture entirely and none of which are always available.

It does not cover Encrypted Client Hello, which removes the SNI leak this lesson relies on. When it is widespread, the observable set shrinks again, and lesson 05's reasoning is what carries you through that.

Two connections to two servers is a demonstration, not a survey. Real TLS deployments vary in ways this capture does not show.

It does not define proficiency, scoring, or completion. One assessment of one capture is a single sample.
