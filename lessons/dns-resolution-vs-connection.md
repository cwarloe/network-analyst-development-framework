# D1.1 — A name resolved. Did the service respond?

A colleague says the portal is up because DNS returned an address. What did they actually establish?

**Outcome:** Run a normal DNS lookup in the approved lab, inspect its packets in Wireshark and distinguish name-resolution evidence from application-connection evidence.

**Time:** 15–20 minutes after lab readiness. **Requires:** a learner VM with Wireshark, a native DNS client, approved loopback capture permission and the instructor-prepared [DNS fixture](../lab/README.md#run-the-controlled-dns-failure-lab). The fixture answers real DNS traffic but is not a production resolver and does not provide the portal at the returned documentation address. Never change your VM's DNS settings or query public resolvers for this task.

## 1. Set up the observation

A name is a label; an A record supplies an IPv4 address. Neither a returned address nor a successful DNS response establishes that an application has accepted a connection.

Open Wireshark. Choose the local loopback capture interface (`lo` on typical Linux systems or the Npcap loopback interface on supported Windows systems). Set the **capture** filter to:

```text
udp port 1053 and host 127.0.0.1
```

Use the actual assigned port if it differs. Start capturing. If you cannot capture, report a lab readiness problem; do not substitute a prepared screenshot or table.

## 2. Worked example

Before you query, predict which endpoint will receive the request and what a successful answer will establish.

Open the terminal on the same VM. Choose your OS:

```bash
dig @127.0.0.1 -p 1053 +time=1 +tries=1 +norecurse +noedns portal.training.test. A
```

```powershell
nslookup -port=1053 -timeout=1 -retry=1 -type=A portal.training.test. 127.0.0.1
```

Stop the capture. If Wireshark does not decode these UDP packets as DNS, select a matching packet and use **Analyze → Decode As** to assign the lab UDP port to DNS. Apply the **display** filter:

```text
dns.qry.name == "portal.training.test"
```

Select the request and response. Expand **Domain Name System** (the request may also show UDP endpoint details in the User Datagram Protocol section). Compare the request's question with the response's question and answers. The normal control should return A `192.0.2.10` and NOERROR. If not, stop and report the environment problem.

**Worked conclusion:** The lab DNS endpoint returned an IPv4 address for the portal name. This observation establishes the reply, not that the portal is up. To determine application availability, I would need an authorized connection or application-specific observation at the actual service endpoint. This lab address is reserved for documentation and must not be probed.

## 3. Your turn

A colleague needs the IPv4 address for `archive.training.test.`. Start a fresh capture. Without copying a result, adapt the command to query this name and use Wireshark to find its response.

Submit:
- Your actual command and display filter.
- Request and response frame numbers; the question type, returned address and response code.
- One sentence answering whether the reply proves the archive application is reachable, and the evidence you would need to check that claim.

Save the actual capture as PCAPNG and your short handoff. Restore the temporary Decode As mapping after use. Your reviewer will ask what a different application observation would add. Preserve your first answer before revising it.

Next: [D1.2 — Which reply belongs to the question?](dns-pair-exchange.md).
