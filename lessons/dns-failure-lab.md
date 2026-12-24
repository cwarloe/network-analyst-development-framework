# D2.3 — A name did not resolve. What actually failed?

Three teammates report a lookup problem. One says the name must be wrong; another says DNS is down. Your job is to distinguish what happened at the DNS protocol level before recommending a next check.

**Outcome:** Given a prepared analyst VM and assigned names, perform real DNS queries, distinguish a positive address answer, a negative/empty answer, a server error and an absent reply, and hand off a reproducible finding with a next diagnostic.

**Time:** 25–35 minutes after VM readiness. **Requires:** a prepared VM (Windows or Linux) with a DNS client (`dig` or `nslookup`) and the running [controlled DNS lab](../lab/README.md#run-the-controlled-dns-failure-lab). Optional: approved Wireshark access to the loopback interface. The lab uses actual UDP request/reply traffic against an instructor-controlled fault fixture, not an internet resolver or a full enterprise DNS service. Work only against the assigned local endpoint.

| Observable action | Evidence |
|---|---|
| Make a scoped DNS query | Actual command, requested type, target and observed output |
| Interpret the response | Response code, relevant answer or observed absence, and what that can establish |
| Distinguish explanations | A control query, a justified next diagnostic and a revised handoff |

## 1. Worked example: an address is returned

Your VM has a DNS endpoint at `127.0.0.1`, UDP port `1053`. This is a special lab service, deliberately separate from the VM's normal DNS service. The instructor will tell you if a different high port was assigned. Never change the workstation's DNS settings.

A teammate asks whether the service name `portal.training.test.` returned an IPv4 address. Predict what evidence would answer that question before running a lookup.

Open a terminal inside the VM. Use the appropriate command (the trailing dot keeps the name fully qualified):

**Linux (`dig`):**

```bash
dig @127.0.0.1 -p 1053 +time=1 +tries=1 +norecurse +noedns portal.training.test. A
```

**Windows (PowerShell or Command Prompt, `nslookup`):**

```powershell
nslookup -port=1053 -timeout=1 -retry=1 -type=A portal.training.test. 127.0.0.1
```

Read the output from your actual tool. The prepared fixture sends an A answer of `192.0.2.10` with response code NOERROR. In `dig`, look for the status in the header and the address in the answer section. `nslookup` may first attempt to identify the server by reverse lookup; the label for that server is not the result for the assigned name. Inspect the actual requested name's result. If the positive control does not work, stop and notify the instructor.

**Worked handoff:** "I queried the assigned local endpoint for an A record of portal.training.test. The DNS response contained 192.0.2.10. The address was returned by this fixture, but DNS does not prove that an application at that address exists or is reachable. To investigate application availability I would seek an authorized service-specific observation."

If you are learning DNS record types, this is the moment to recall that A is IPv4 and AAAA is IPv6; the same name may have one and not the other.

## 2. Guided practice: a name without the requested data

The next teammate says the IPv6 lookup for `archive.training.test.` returned no address.

Before testing, predict how the response would differ if the name did not exist at all versus if it merely lacked an AAAA record.

Use the same tool and local endpoint to query each:

- `archive.training.test.` — AAAA
- `archive.training.test.` — A
- `missing.training.test.` — A

Write down the observed results and explain the difference in your own words. If you need help interpreting the result after your first attempt:

- **NOERROR** describes the protocol response, not necessarily receipt of the requested address. A relevant empty answer with the appropriate negative-response context is consistent with NODATA.
- **NXDOMAIN** communicates that the queried name does not exist according to that DNS response.
- A returned DNS error is evidence of a reply; it differs from receiving no response.

If available, use Wireshark to inspect your actual query/reply pairs. Capture only the approved loopback traffic for UDP port 1053. Because this uses a nonstandard port, if the packets are not decoded as DNS, use a temporary **Analyze → Decode As** mapping to DNS for that port. Stop the capture after your assigned queries and restore the temporary mapping afterward. The source port and transaction identifier help associate requests and replies. If packet capture is unavailable, preserve the actual command output and identify that evidence limitation.

## 3. Independent investigation

Two more employees report failures, for `reports.training.test.` and `backup.training.test.`. They both need an A record.

Are the reports consistent with one undifferentiated outage? Determine what actually happens for each name. Select a positive control by rechecking the already established portal name; optionally repeat the control after both failed lookups. Before running the test, predict what the control might help distinguish.

Without the worked commands in front of you, choose and run the scoped queries against the same local endpoint. Save the actual outputs, not just the names of the failure categories.

Submit one short incident handoff:

- Direct answer to the shared outage claim, with the specific endpoint and observation time.
- Actual commands, query types and response evidence for both reports and the control.
- Distinguish a returned error from a missing reply; an unanswered request does not disclose why no reply arrived.
- One additional useful observation for each problem and why it could change your judgment.
- Any tool or conceptual help used.

Your reviewer will supply an additional server-side observation after you submit. Save the original handoff. Revise it against the new evidence; describe what changed and what remains unknown. Do not read the source configuration to find the answer before completing your investigation.

In a later session, use a distinct preflighted DNS case, preferably a standard DNS service in an isolated multi-VM network, where you must decide which failure pattern applies without these prompts.

This fixture is synthetic by design, but queries and responses are real network messages. It does not represent traffic on an operational network. Technical references: [DNS terminology (RFC 9499)](https://www.rfc-editor.org/rfc/rfc9499.html), [negative responses (RFC 2308)](https://www.rfc-editor.org/rfc/rfc2308.html), [Windows nslookup options](https://learn.microsoft.com/en-us/windows-server/administration/windows-commands/nslookup-set), [Wireshark Decode As](https://www.wireshark.org/docs/wsug_html_chunked/ChCustProtocolDissectionSection).
