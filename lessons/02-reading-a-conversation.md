# Lesson 02 — Reading a Conversation

- **Outcome:** Given a native packet capture and an operational question, identify a TCP conversation, reconstruct the application exchange, and hand off separate transport, application and business-outcome findings with packet references and a next evidence request.
- **Capability targets:** OC-1, OC-2, OE-1. **Evidence families:** EF-1, EF-2.
- **Time:** 60–90 minutes after lab readiness.
- **Requires:** Wireshark or tshark on the authorized analyst workstation. Worked evidence: [02-conversation.pcap](../assets/pcaps/02-conversation.pcap). Guided and independent recordings are staged separately by the instructor using the conversation lesson spec. Security Onion is an optional indexed extension after the packet work.
- **Assumes:** [Lesson 01](01-what-the-analyst-is-for.md). You can separate observed evidence from interpretation and judgment.

## The decision

Read [Who Is Talking to Whom?](../narrative/01-who-is-talking-to-whom.md). Leah asks a practical question: **did the finance export complete?** Ethan recognizes the handshake and HTTP 200, but neither answers her business question. Your job is to reconstruct what the machines actually exchanged, then give Leah an answer that she can act on.

## A map of the conversation

A host has an IP address. A service listens on a transport port. When a client establishes a TCP connection, its IP and source port, the server IP and destination port, and the transport protocol identify the conversation in context. A second source port may identify a different connection, even where the IP pair is unchanged.

```text
Client socket                         Service socket
192.0.2.10:42876                     198.51.100.20:80
       | -------- SYN -------------> |
       | <------- SYN, ACK --------- |  TCP establishment
       | -------- ACK -------------> |
       | -------- HTTP GET --------> |  Application request
       | <------- ACK -------------- |  Received TCP bytes
       | <------- HTTP response -----|  Application response
       | -------- ACK -------------> |
       | <------ FIN / ACK --------> |  TCP termination
```

The arrows represent directions, not a fixed packet count. TCP acknowledgments establish receipt at the peer's TCP stack, not application processing. HTTP statuses describe a server's response to a request, not an entire business process. A closing FIN is one endpoint's indication that it has no more bytes to send.

Three progressively different questions emerge:

- Did TCP establish between these endpoints?
- What did the application ask for and what response did it receive?
- Did the business operation actually complete?

You may be able to answer the first two from the packets and still need a service record to answer the third.

## Worked example — follow Ethan's reporting-service incident

Open the staged `02-conversation.pcap` in Wireshark (**File → Open**). If you are new to the tool, consult [Wireshark: a first look](wireshark-first-look.md). The packet list shows individual frames; clicking one changes the decoded fields below; the bottom pane shows captured bytes. The display filter changes which frames you see, not the recording.

### Find the conversation

1. Enter `tcp` in the display-filter box and press Enter.
2. Select frame 1. Expand Internet Protocol and Transmission Control Protocol. Record source/destination IP and port. The opening SYN is from 192.0.2.10:42876 to 198.51.100.20:80.
3. Right-click frame 1 → **Follow → TCP Stream**. This selects that one TCP conversation and reassembles its data bytes. For the fixed story capture the first stream index is 0; the second is 1. Close the stream window; its filter stays applied. Clear the display filter to see all frames again.

A command-line alternative for the first stream, from the repository root:

```bash
tshark -n -r assets/pcaps/02-conversation.pcap -Y 'tcp.stream == 0' -T fields -e frame.number -e ip.src -e tcp.srcport -e tcp.dstport -e tcp.len -e http.request.uri -e http.response.code
```

### Trace the first exchange

| Frames | Evidence | Meaning |
|---|---|---|
| 1–3 | SYN, SYN/ACK, ACK | TCP establishment observed in both directions. |
| 4–5 | GET /api/v2/export?page=1; 151 TCP payload bytes; peer ACK | Request bytes sent and acknowledged. |
| 6–7 | HTTP 200 OK; 207 TCP payload bytes including headers; peer ACK | Response observed and its bytes acknowledged. |
| 8–10 | Server FIN/ACK, client FIN/ACK, server ACK | Orderly close observed. |

In Follow TCP Stream, the HTTP response contains a 90-byte JSON body:

```json
{"report":"finance-export","rows":1284,"generated":"2026-08-19T09:14:22Z","format":"json"}
```

The body describes a report; it is not the 1,284 rows. Leah's question cannot be answered by the path name or status code. The application owner explains that this endpoint returns report metadata.

### Compare the second exchange

Clear the filter then use `tcp.stream == 1`. Repeat Follow TCP Stream.

| Frames | Evidence | Meaning |
|---|---|---|
| 11–13 | SYN, SYN/ACK, ACK; source port 42886 | A new, separately established connection. |
| 14–15 | GET /api/v2/admin/users; peer ACK | Request bytes acknowledged. |
| 16–17 | HTTP 403 Forbidden; 144 TCP payload bytes including headers; peer ACK | Server reported refusal, even though TCP delivered a response. |
| 18–20 | Server FIN/ACK, client FIN/ACK, server ACK | Orderly close observed again. |

Frame 16's body says `{"error":"insufficient_scope","code":"E403"}`. This is the service's reported reason; it does not identify the actual policy or authenticate a user. Both requests have the same User-Agent `harrow-sync/3.21`. That is consistent with a shared workflow but not proof of the same process.

**Worked handoff to Leah:** Both observed TCP conversations established and closed normally (frames 1–3, 8–13, 18–20). The first request received 200 and a report-metadata body (4, 6); the subsequent administrative request received 403 with an insufficient-scope message (14, 16). I cannot establish that the export completed or identify who ran the requests from this capture. Please provide the expected export workflow and the matching job or application log if completion needs verification.

Carry the method, not the frame numbers: identify the stream; read both directions; inspect the response body; name the layer for each claim; identify what remains unknown.

## Guided practice — inventory service

The instructor has staged `conversation-a.pcap` in your assigned lesson folder. These are genuine locally recorded TCP/HTTP requests to an isolated training fixture on port 18089. They are not the reporting-service incident.

The inventory owner says the application cannot retrieve a stock list. An operations colleague says the service is up. Explain how both reports could be compatible.

1. Open the capture in Wireshark. If HTTP is not automatically decoded on the assigned nonstandard port, select a packet, choose **Analyze → Decode As**, select HTTP for that TCP port, and apply the change. The command-line equivalent uses `-d tcp.port==18089,http`.
2. Apply `http.request` to locate relevant requests; examine method, Host, URI and TCP stream. If needed use `tcp.port == 18089` and Follow TCP Stream to read the plaintext.
3. Apply the actual `tcp.stream == N` filter to each relevant stream (replace N). Since both endpoints use 127.0.0.1, identify roles by the opening SYN and the destination service port, not by IP.
4. For each task, record one frame establishing the request, the response status and the relevant response body. Find the establishment and termination evidence; record actual frames instead of assuming the worked example's counts.
5. Write the owner a short handoff: what the transport evidence establishes, what the health check establishes, what the stock-list reply establishes, and which next observation would discriminate a service-side cause.

Save your first draft, then get guided feedback from the reviewer. A health check is evidence for that endpoint, not a guarantee that every service operation works.

## Independent practice — dispatch completion

Open the separately staged `conversation-b.pcap`. It is another genuine recording with a different application task and different evidence. Do not inspect it before completing the guided case.

The dispatch supervisor asks whether job 42 has actually left the facility. A colleague says that all web requests returned successfully. Prepare a concise evidence-based handoff for the supervisor and application owner. No frame numbers, status codes or outcomes have been supplied to you.

Produce:

- The relevant conversation(s), endpoint/port and stream references; distinguish relevant traffic from incidental checks.
- Evidence of TCP establishment and observed termination, plus the application request, response status and payload.
- An answer to the actual dispatch question that is no stronger than the captured evidence.
- One specific missing record or observation that could establish completion.
- The original handoff, filters and frame references. Save it before feedback; add a separate revision afterwards.

Use Wireshark or tshark. If needed, ask the reviewer for one optional help level at a time (nudge, concept, then tool scaffold); record help used without changing the original attempt. If the capture or native tool is missing, stop and have the lab corrected rather than substitute a table.

## Optional indexed extension — Security Onion

After the packet work, [import the story capture on its own](security-onion-groupby-primer.md#import-and-recover-the-scope) in an authorized Security Onion Import environment. Use the import ID and the actual packet timestamp range if needed (from the capture's properties). Locate the actual connection dataset and expand a document; use its own `log.id.uid` to find the related HTTP event. Consult [field names](field-names.md) if the source uses a different naming convention.

A Zeek connection summary describes transport observations; HTTP records summarize application data. Do not assume old UIDs are reusable or that the HTTP record contains the response body. The capture contains evidence that the summary can omit. Compare native indexed fields to the packet trace. If indexing is not verified, note the limitation, do not manufacture rows, and retain the packet assessment. Live ingestion for this particular capture remains unverified.

## Reviewing your own work

Keep the three products separate: transport evidence, application evidence and business conclusion. Review [the companion](02-reading-a-conversation-reviewer.md) only after attempting the relevant case. Where your conclusion exceeds the evidence, add a revision explaining what you changed and why. On an authorized shift, apply the same distinction before passing an application ticket to the network or service owner.

Next, [Before You Look](e03-before-you-look/README.md) requires you to predict the next event **before** viewing the rest of the capture. Keep the conversation map and original evidence references; they are the foundation for that move.

The story capture was generated against real lab sockets and addresses rewritten into documentation ranges. The staged practice captures are fresh loopback traffic. This is not evidence of learner proficiency, actual operational incidents, or Security Onion ingestion.
