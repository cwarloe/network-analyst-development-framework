# D3.1 — Where did the request fail?

An operations teammate says, "The portal is down. I think it's DNS." Your task is to decide what the available observations establish and what the service owner should check next. Do not change either service.

**Outcome:** Given a prepared VM, service inventory and reported symptoms, test at least two plausible explanations, choose discriminating DNS and HTTP observations, and deliver a reproducible, revisable handoff.

**Time:** 30–40 minutes after VM readiness. **Requires:** the [D3.1 lab](../lab/README.md#run-the-dns-and-http-troubleshooting-lab), an authorized learner VM with `dig` or `nslookup` and `curl`. Prerequisite: [DNS failure patterns](dns-failure-lab.md). This is actual DNS/HTTP traffic in a controlled loopback environment, not a production incident or an indexed Security Onion investigation.

## What was assigned

The exercise service inventory says all three names should have IPv4 address 127.0.0.1 and expose HTTP GET `/health` on port 18080. An available health endpoint normally returns 200. Use the instructor's assigned ports if different.

| Authorized name | Service |
|---|---|
| orders.training.test | Orders |
| catalog.training.test | Catalog |
| reports.training.test | Reports |

The local DNS fixture is at 127.0.0.1, UDP port 1053. It is not the workstation's default resolver. You can query it directly, then separately test the assigned web endpoint with a one-request address override. Do not edit hosts files or system DNS, use public resolvers, or contact any other target. Your objective is to isolate the dependency, not bypass security in a real network.

## 1. Follow a complete investigation

The Orders teammate reports that their health endpoint is not working.

Before looking at the results, make two predictions:

- If the name cannot be resolved to the expected address, what should the DNS evidence show?
- If the name resolves but the application cannot handle the request, what observation would you need beyond DNS?

Use your actual DNS tool:

```bash
dig @127.0.0.1 -p 1053 +time=1 +tries=1 +norecurse +noedns orders.training.test. A
```

On Windows:

```powershell
nslookup -port=1053 -timeout=1 -retry=1 -type=A orders.training.test. 127.0.0.1
```

The prepared case returns an A answer of 127.0.0.1. This shows the requested address was provided by the assigned DNS fixture. It does not show that an HTTP request succeeded.

Test the specific HTTP health endpoint at the documented lab address, preserving the intended hostname:

```bash
curl --noproxy "*" --max-time 3 --resolve "orders.training.test:18080:127.0.0.1" -i "http://orders.training.test:18080/health"
```

In Windows PowerShell, use `curl.exe` with the same arguments. The address override is deliberately limited to this command: it bypasses normal DNS for this request, not the workstation's system settings. It preserves the hostname so the request reaches the intended virtual service. `--noproxy "*"` keeps the test local.

The prepared case returns HTTP **503 Service Unavailable**. The HTTP endpoint replied but reported it could not handle the request successfully. This is not proof that the configured service is overloaded, under maintenance, or compromised; we need additional service-side evidence. If actual lab results differ, report that before using the worked conclusion.

**Worked handoff:** "For Orders, the assigned DNS endpoint provided the expected IPv4 address. Direct HTTP access to the named health endpoint at that address returned 503. Name resolution failure does not account for the observed health response. I would ask the application owner to examine the corresponding application/dependency logs, rather than initiate a DNS repair. These checks concern the current test, not every user's experience."

## 2. Guided practice

Catalog's teammate reports the same symptom from earlier today. Before testing, describe how you would decide whether the problem is still observable and what each successful test would establish.

Use the same endpoint inventory, choose the two observations, and compare your expectation with the current result. Write two sentences explaining whether you can reproduce the reported failure and what historical evidence you would request if you cannot.

Optional help: the worked commands can be adapted by replacing the name, not the specified address or ports. Record that you used the help if you do.

## 3. Independent situation

The Reports teammate now says their portal will not open and asks you to restart the application.

Select and perform the observations you need to determine whether restarting the application is warranted by the available evidence. First record your hypotheses and which observation could discriminate between them, then investigate. Keep within the named service and local endpoint. Do not consult the fixture configuration or instructor-side logs before submission.

Save the first handoff before feedback:

- The operational question and your current recommendation.
- For each claim: actual command, name, query type, endpoint, UTC or local time with offset, and observed response evidence.
- Distinguish the normal name-based dependency from the explicit-address HTTP test. Which observation supports or weakens each hypothesis?
- What remains unknown? Identify one additional observation that could clarify the root cause, and why.
- Any help used.

After the first handoff, ask the reviewer for a new relevant observation; revise the note separately. Write what changed and why.

**Later transfer:** Investigate an unfamiliar DNS/HTTP case inside a locally preflighted multi-VM lab, preferably with Security Onion telemetry. Locate the matching scope, compare client and indexed evidence, and distinguish what each establishes. Do not simply repeat these three known local cases and label that transfer.

Technical references: [curl address override](https://curl.se/docs/manpage.html#--resolve), [HTTP status semantics RFC 9110](https://www.rfc-editor.org/rfc/rfc9110.html), [DNS failure patterns](dns-failure-lab.md).
