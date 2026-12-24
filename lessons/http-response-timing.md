# T2 extension — The request worked; why did it take so long?

A service owner reports that several HTTP requests took much longer than usual, but all returned success. The network team is asked to investigate. Before assigning the incident to either the network or application team, locate **where the elapsed time accumulated** using your own measurements.

**Outcome:** Given an authorized local HTTP service and a user report of slowness, measure real connection, response-start and response-completion times; corroborate with packet timing; distinguish observable delay intervals from an unproved root cause; recommend the next discriminating check.

**Time:** 30–40 minutes after readiness. **Requires:** native curl, Wireshark with approved loopback capture permission, and an instructor-prepared [HTTP timing fixture](../lab/README.md#run-the-http-response-timing-lab). Complete [TCP/HTTP conversation](tcp-http-live-conversation.md) first if you cannot yet identify a TCP connection and its HTTP request. This fixture uses real TCP and HTTP; it deliberately delays application writes, not packets in transit. No external probes or system changes are required.

## Locate the time before diagnosing it

Think of the client observing four milestones:

```text
start ─── TCP connected ───── first response byte ───── last response byte
       connection phase      waiting for response       response delivery
```

The client-side stopwatch includes time spent by endpoints and the path. A long interval to the first byte does not by itself establish that the application was slow, and a long interval during delivery does not prove loss or congestion. Look for corroboration, then decide what another vantage point would add.

### Worked example: a healthy comparison

Open Wireshark on the approved loopback interface (typically `lo` in Linux, Npcap loopback adapter in supported Windows). Set the **capture** filter:

```text
tcp port 18081 and host 127.0.0.1
```

Start capture and execute this bounded request on the same VM. Replace port 18081 throughout if the instructor assigned another one.

```bash
curl --disable --noproxy "*" --http1.1 --max-time 8 --silent --show-error --output /dev/null --write-out 'status=%{http_code} connect=%{time_connect} first=%{time_starttransfer} total=%{time_total}\n' http://127.0.0.1:18081/status
```

In PowerShell use `curl.exe` and replace `/dev/null` with `NUL`. The body is discarded from the terminal; it remains in the actual capture. Save the full recording as `status.pcapng` under a new filename in your work folder. Record the measured native command output, not the numbers in a worked example.

Curl's three times are **cumulative from the start of the request**, in seconds. For this local plain-HTTP request to an IP literal:

- Connection time = connect.
- After connection until first byte = first minus connect.
- First byte until completion = total minus first.

Use the differences rather than adding the cumulative times. A different setup (DNS resolution, proxies, redirects or TLS) changes the interpretation of these intervals; the command here explicitly avoids those extra stages.

In the capture, use `tcp.port == 18081`. Select a packet from the exchange, note its TCP stream number, then filter to that stream with `tcp.stream == 0` (substitute your actual number). Set **View → Time Display Format → Seconds Since Beginning of Capture**. Note the SYN, SYN/ACK and ACK timestamps; locate the client GET in HTTP details or **Follow → TCP Stream**. For a nonstandard port, use **Analyze → Decode As** HTTP as needed. Identify client and server by port, not by their identical loopback addresses.

Now narrow to `tcp.stream == 0 && tcp.len > 0`. Inspect the raw bytes in the TCP payload / packet bytes pane. The response begins with an HTTP status line and ends with the body marker `part-two`. Identify those two byte ranges (they may occur in the same frame). Record the frame numbers and timestamps. In this simple fixture the GET and first response typically appear very quickly one after the other, as does the end of the response. The exact measurements vary by run.

**Worked handoff:** The captured exchange establishes TCP, returns HTTP 200 and completes promptly relative to this lab's subsequent cases. It supports a healthy comparison for this request, not a claim that every path or service is healthy. The observed client times and payload frames are the supporting evidence. If timing is unexpectedly long even for this control, check lab readiness before interpreting another case.

## Guided practice: another request is slow

The ticket concerns the local `/inventory` request. Predict a possible slow interval before collecting its evidence. Start a new capture, adapt only the path in the curl command, and save the resulting full capture separately.

1. Calculate all three intervals from the actual curl output. Compare with the control.
2. Locate the GET and the **first segment carrying response bytes**. Measure the intervening time using packet timestamps.
3. Locate the segment that carries the final body marker. Measure how much time passes from the first response segment to that segment.
4. Check for TCP analysis indications such as `tcp.analysis.retransmission || tcp.analysis.fast_retransmission || tcp.analysis.duplicate_ack` within the stream. These are dissector indications, not proof of loss or proof of its absence. Record what the scoped capture shows.

Be careful: a reassembled HTTP response may be attached to the final packet by the dissector. Do not use that frame as the first response byte without checking the underlying TCP payload. The difference between the terminal stopwatch and packet timestamps is not necessarily error: the clocks measure different boundaries.

Write a short note identifying which interval dominates. What additional application-side measurement could distinguish processing or queuing delay from a path delay? If the packet evidence contradicts the prediction, revise it.

## Independent ticket — loading or waiting?

A second owner reports the receipt page takes about as long as the inventory page. The operations lead proposes the same cause for both tickets and wants to queue them together. Investigate `/receipt` with a fresh capture and independent native curl observation. Decide whether the evidence supports treating these as the same observed timing behavior.

Submit:

- Initial prediction, exact command/output, raw capture and relevant filters/frame times for both cases and the control.
- The phase comparisons (connect, wait, delivery), including any evidence of retransmission or its absence within the capture.
- Bounded conclusion on whether the tickets show the same behavior, one plausible alternative, and the next evidence you would request. Do not declare a network or server fault solely from elapsed time.

Ask your reviewer for further operational evidence **after** submitting. Preserve the initial work and produce a short revised handoff identifying what changed.

## Later transfer — a third service

In a later session, an archive request is reported as slow. Repeat your investigation on the previously unexamined `/archive` endpoint. No step-by-step diagnostic prompts are provided this time. Decide whether the observations justify one fault interval or more than one. Preserve the measurements, capture, initial recommendation and revised response after reviewer feedback. If you have already studied the archive behavior, record it as further practice rather than unfamiliar transfer.

Stop the capture and undo only your temporary Decode As mapping when finished. All packets here are local application test traffic. No remote network impairment or Security Onion indexing has been established. A later indexed extension would require a separately prepared standard-port, sensor-visible recording with an actual verified import, not projected logs.
