# Evidence scope: when a packet search returns nothing

**Shift assignment:** The service desk has a successful DNS observation but no HTTP record in a capture. They ask whether the workstation contacted the service. Determine whether the evidence actually answers the question before closing the ticket.

**Outcome:** Given an authorized two-protocol test fixture, collect two packet views of the same live workload, distinguish acquisition scope from display scope, and make a bounded finding that another analyst can reproduce. Then repeat on a separate case. This is a practical extension of [vantage point and evidence](05-vantage-point-and-evidence.md), not a new proficiency level.

**Time:** 30–40 minutes. **Requires:** an authorized disposable learner VM, native dig and curl, Wireshark (or native tshark for analysis), and approved loopback capture access. The instructor runs the existing [DNS/HTTP fixture](../lab/README.md#run-the-dns-and-http-troubleshooting-lab) on the same VM. Use only the fixture, not a real resolver or application.

## Worked example: one workload, two views

A capture filter is applied before packets are retained; a display filter hides packets in an already retained recording. Clearing a display filter can restore the view but cannot restore packets that were never captured.

```text
                     One actual loopback workload
                              |
                     DNS + HTTP packets
                       /            \
             DNS-only capture    DNS + HTTP capture
                  |                     |
             DNS retained        Both protocols retained
```

Use a new work folder for each attempt. In two capture terminals, start these actual native captures at about the same time. The interface is the approved Linux loopback interface; substitute only instructor-assigned ports if different. Stop with Ctrl+C after the commands in the workload terminal finish, allowing both captures to flush. Do not use an existing output filename.

```bash
tcpdump -i lo -nn -s 0 -w narrow.pcap 'host 127.0.0.1 and udp port 1053'
```

```bash
tcpdump -i lo -nn -s 0 -w broad.pcap 'host 127.0.0.1 and (udp port 1053 or tcp port 18080)'
```

Only run under the already approved capture identity; if permission is denied, stop and ask the instructor. Do not configure permissions or elevate independently. Wait until both say they are listening. In the third terminal:

```bash
dig @127.0.0.1 -p 1053 catalog.training.test. A +tries=1 +time=2
curl --disable --noproxy '*' --max-time 5 --resolve catalog.training.test:18080:127.0.0.1 -i http://catalog.training.test:18080/health
```

The curl request explicitly uses the fixture address, rather than relying on the DNS reply to select the destination. Preserve both client outputs and both captures.

Open the narrow capture in Wireshark. Use Analyze → Decode As to set UDP 1053 to DNS if needed. Inspect the question and reply, then apply the display filter `tcp.port == 18080`. Record the displayed count; clear the filter and search again. Open the broad capture and use the same display filter. Decode TCP 18080 as HTTP if needed. Inspect the request and response using Follow TCP Stream or HTTP details. Record the status and frame numbers.

**Worked finding:** The narrow recording can support a DNS observation but its acquisition filter excludes HTTP. A zero HTTP result there cannot establish that HTTP did not occur. The broader recording can corroborate the actual HTTP request and its response. A DNS answer alone cannot establish the application result. This finding refers to the observed workload and filters, not every packet on a network.

## Guided contrast: recover a hidden observation

Repeat the capture procedure in a new folder using `orders.training.test` in both commands. In the broad recording, apply the display filter `udp.port == 1053`. Write an initial observation. Clear the filter and locate the TCP request and HTTP response. Compare the result with the narrow recording. Did the acquisition or the display filter cause the missing HTTP evidence in each view?

If working with a native CLI analyst workstation, the corresponding read-only analysis commands are below. The capture is created during your lab, not shipped in the repository. The separate native capture regression verifies these protocol observations on fresh captures.

```bash
capture=./broad.pcap
tshark -n -r "$capture" -d udp.port==1053,dns -d tcp.port==18080,http -Y 'dns'
tshark -n -r "$capture" -d udp.port==1053,dns -d tcp.port==18080,http -Y 'http.request || http.response'
```

Record the HTTP response and explain what it does and does not establish. If the client output and packet evidence disagree, investigate the capture scope and timing first; do not invent a cause.

## Independent ticket: a different evidence gap

The reports application owner says a negative DNS response establishes that no HTTP exchange could have occurred. The lead supplies three details: the target is `reports.training.test`, the authorized test service address is 127.0.0.1, and the local DNS and HTTP ports are unchanged.

Use a new work folder. Choose a broad capture and a deliberately restricted capture that retains HTTP but excludes DNS. Predict what each source would show under the competing explanations. Run the two approved native client checks for the reports case, then inspect the raw captures without relying on the worked conclusions. Determine whether the DNS observation and the direct HTTP test support the owner's assertion. The direct address override is a distinct controlled test, not proof that a normal application resolved the name.

Submit the two capture filters, capture interface and UTC time window, client output, frame references and a one-paragraph handoff. Include what a missing record actually means, what cannot be inferred, and what additional observation would resolve the remaining question. Preserve your initial answer and ask the reviewer for feedback; revise in a separate file.

Do not import a nonstandard-port loopback capture into Security Onion and assume the records will exist. A real Hunt extension requires a separately verified sensor-visible dataset or import. This lab demonstrates capture scope, not a remotely positioned sensor, packet loss or live indexed ingestion.
