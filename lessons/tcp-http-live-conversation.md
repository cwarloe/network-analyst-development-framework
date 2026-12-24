# Live conversation lab — a successful connection, an unsuccessful request

A service owner reports that a web request fails. Another person replies, "The network connection worked, so the service must be fine." Before handing the problem to either owner, distinguish the layers using evidence you collect yourself.

**Outcome:** Given the prepared local services, observe a real TCP/HTTP exchange, locate transport establishment, the request, response and termination, and explain what a transport or application observation does and does not establish.

**Time:** 25–35 minutes after readiness. **Requires:** an approved analyst VM with Wireshark, loopback capture access, native curl, and the running [D3.1 DNS/HTTP fixture](../lab/README.md#run-the-dns-and-http-troubleshooting-lab). The fixture is a small controlled application, not an operational service. You do not need to modify DNS or the hosts file. If you completed D3.1, the service outcomes are familiar; here the task is examining the different transport and application evidence, not treating familiar cases as independent transfer.

## 1. Observe a normal application exchange

The service inventory says Catalog provides GET `/health` at `127.0.0.1:18080`. Use the actual instructor-assigned port if different.

Before accessing it, sketch the expected exchange using arrows: client starts TCP; server responds; client acknowledges; client sends an HTTP request; a response arrives. A TCP acknowledgment tells you something about transport, not whether the application can fulfill the request.

In Wireshark, start capturing the approved loopback interface (Linux `lo` or the Windows Npcap loopback adapter). Use **capture** filter:

```text
tcp port 18080 and host 127.0.0.1
```

From a terminal on the same VM run:

```bash
curl --noproxy "*" --max-time 3 --resolve "catalog.training.test:18080:127.0.0.1" -i "http://catalog.training.test:18080/health"
```

On Windows use `curl.exe`. This is a one-request address override; it does not test the workstation's normal DNS resolution. Stop the capture, save it as `catalog.pcapng`, and use **Analyze → Decode As** for HTTP if the nonstandard port is not automatically decoded.

Apply the display filter `tcp.port == 18080`. Pick a packet in the exchange, expand TCP, locate its stream index, and filter the whole conversation using `tcp.stream == 0` (replace 0 with its actual stream number). Verify the client and server roles using the destination service port and the opening SYN, not their identical loopback IPs.

Locate:
- SYN, SYN/ACK and the client's acknowledgment. Expand TCP flags.
- The HTTP GET and its response. If reassembly puts the HTTP fields in a later frame, follow the decoded stream rather than assuming one application message equals one packet.
- The TCP termination evidence near the end of the stream. Record what you observe; do not require an exact frame count.

The fixture's expected HTTP result is 200. Compare curl's status with the native capture (use **Follow → TCP Stream** or the HTTP details). Save your frame references. A successful response is evidence about this request and endpoint; it does not certify every application function.

## 2. Guided contrast — the transport worked, but the request did not

Start a fresh capture. Adapt the curl request to `orders.training.test` using the same lab address, port and path. Before you run it, predict whether an HTTP error response necessarily implies that the TCP handshake failed.

Save the new capture as `orders.pcapng`. Locate the same milestones. Compare the actual results with the first exchange.

Write a short technical note: which layer reached its expected state, which did not, and what one additional observation would distinguish a genuine service-side problem from the controlled lab response shape? Restore any temporary Decode As setting when finished.

## 3. Transfer to another recording

Open the instructor-staged [02-conversation.pcap](../assets/pcaps/02-conversation.pcap). It contains two historical lab conversations. If you already read [Lesson 02](02-reading-a-conversation.md), disclose that familiarity and treat this as practice.

A colleague reports that an administrative request failed. Without using your loopback capture's addresses, locate the relevant request and response using native Wireshark. Reconstruct the transport and application event sequence. Determine whether the evidence supports a transport-establishment problem, an application response indicating refusal, or something else.

**Optional indexed extension:** If an authorized Security Onion Import lab is ready, use the separately imported recording in Hunt. Preserve its import scope, use the original UTC interval **2026-08-19 05:20:35–05:20:36**, and locate related connection and HTTP evidence using the actual UID. Do not equate indexed connection summary with the full captured transaction. If import or field verification fails, report the limitation; do not replace it with fabricated logs.

Submit your original trace-based handoff with the filters, relevant packet numbers, actual HTTP status, connection observations, next evidence request and any help used. Explain why an HTTP response and a completed TCP connection are compatible even when the request does not succeed. Revise after reviewer feedback. Use a different preflighted capture for later unfamiliar transfer.

This practical lab supplements [Lesson 02](02-reading-a-conversation.md). It uses actual localhost traffic and existing captured protocol evidence; native Wireshark learner-context testing and the optional Security Onion import remain required.
