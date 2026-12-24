# Live TLS lab — the server answered, but what can the sensor see?

The web service owner reports that the same HTTPS health request succeeded before and after a protocol upgrade. A network analyst notices that the certificate is no longer visible in the newer connection and suggests an authentication failure.

Your task is to compare real encrypted conversations and state what the packet vantage point, endpoint, and optional indexed evidence establish separately.

**Outcome:** Capture and identify TLS 1.2 and TLS 1.3 handshakes, distinguish the negotiated version from the legacy version field, compare visible server identity evidence, and make an evidence-bounded judgment about an apparently missing certificate or failed HTTPS request.

**Time:** 30–40 minutes after readiness. **Requires:** Wireshark, native curl, loopback capture permission, and the instructor-prepared [TLS lab](../lab/README.md#run-the-live-tls-visibility-lab). Prerequisites: [live TCP/HTTP lab](tcp-http-live-conversation.md) or equivalent knowledge of TCP/HTTP. No public destination, credential, system trust change or decryption key is required.

## 1. Observe a normal TLS 1.2 request

The lab has two HTTPS listeners on the same local VM, with the same service name and application response, but different TLS versions. Your instructor provides the fresh public certificate file, `lab-cert.pem`, and assigned ports (defaults below). The certificate is narrowly trusted by passing its path to this one curl command; do not install it in a system trust store or disable verification.

Before collecting evidence, predict which of these you should see in a packet capture without keys: TCP endpoints, the negotiated TLS version, server name, certificate, the HTTP response status. Keep this prediction for revision.

Start a new Wireshark capture on the approved loopback interface with **capture** filter:

```text
tcp port 18442 and host 127.0.0.1
```

Run this from the directory containing your assigned public certificate (Windows: use `curl.exe` in place of `curl`).

```bash
curl -q --noproxy "*" --max-time 5 --cacert "lab-cert.pem" --resolve "files.training.test:18442:127.0.0.1" -i "https://files.training.test:18442/health"
```

The endpoint should return HTTP 200 and a short JSON health response. If certificate validation fails, stop and report it; do not use `-k` or `--insecure`. A successful command is client-side evidence. Now stop capture and save as `tls12.pcapng`.

If needed, temporarily assign the lab TCP port to TLS under **Analyze → Decode As**. Use `tls.handshake.type == 1` for ClientHello and `tls.handshake.type == 2` for ServerHello. Inspect ClientHello's server name extension, ServerHello's selected protocol and cipher. Use `tls.handshake.type == 11` to locate the certificate message. Expand the actual certificate and examine its subject and validity. Use `tls.record.content_type == 23` to find opaque records. Record your stream and frame references.

**Worked finding:** The client reports HTTP 200 after verifying the assigned certificate. The capture shows the selected TLS 1.2 handshake and its clear certificate message. The HTTP status is an endpoint observation, not readable HTTP in the encrypted packet capture.

## 2. Guided contrast — protocol upgrade

Start a fresh capture on the TLS 1.3 listener with capture filter `tcp port 18443 and host 127.0.0.1`. First predict what the packet evidence will hide compared with the prior connection.

Adapt the same verified curl command to port 18443 in both the address override and URL:

```bash
curl -q --noproxy "*" --max-time 5 --cacert "lab-cert.pem" --resolve "files.training.test:18443:127.0.0.1" -i "https://files.training.test:18443/health"
```

Save as `tls13.pcapng` and decode the lab port as TLS if required. Repeat the prior handshake filters. For TLS 1.3 encrypted records, use `tls.record.opaque_type == 23` (or combine it with `tls.record.content_type == 23` using `||`); Wireshark distinguishes opaque record type from decoded content type. Inspect ServerHello's **Supported Versions** extension for the selected version. TLS 1.3 can carry a legacy version value of TLS 1.2 in that message; the selected extension value `0x0304` is the decisive observation in this fixture.

Does the `tls.handshake.type == 11` filter yield a clear certificate message? Compare to your first capture and the endpoint's actual HTTP status. In a normal full TLS 1.3 handshake, the Certificate message is encrypted after ServerHello; it is not absent merely because a passive sensor cannot decode it. Here the fixture uses ordinary visible SNI, not ECH. Real deployments may behave differently.

Write a short evidence comparison separating direct observations from fixture configuration (which tells you both listeners use the same certificate). Do not infer that the packet trace proves the TLS 1.3 cert is identical to the TLS 1.2 cert.

## 3. Independent troubleshooting check

A teammate used the assigned service's IP via an incorrect host label, `wrong.training.test`, and reports that the connection is insecure. Use the same approved local endpoint, public cert and a fresh capture. Modify the hostname in both URL and `--resolve` to reproduce the reported test. Predict what successful trust validation requires beyond having the certificate file.

Record the actual native curl error and exit status (PowerShell: `$LASTEXITCODE`, POSIX shell: `echo $?` immediately after the command). Inspect the capture for ClientHello and the server's initial response. Do not try to evade validation to make the request succeed.

Submit an analyst handoff explaining:
- What the normal TLS 1.2 and TLS 1.3 captures show, what only the endpoint can establish, and how the version was determined.
- The wrong-host test's actual client error, the packet evidence and the supported explanation. Does the trace alone reveal the client's exact trust decision?
- What one additional observation would help if an operational client reported a similar failure with no endpoint output available?

Preserve your initial prediction and all three captures, exact commands and relevant frame references. Remove temporary Decode As mappings after the exercise. Save the first handoff before reviewer feedback.

## Later transfer

Use the historical [04-tls.pcap](../assets/pcaps/04-tls.pcap) (if unfamiliar) or a distinct approved capture from your instructor. Without the client result, distinguish observable SNI, selected protocol and visible certificate evidence, and identify a claim you cannot resolve without an endpoint or another authorized source. If using Security Onion, import that recording separately and verify actual fields and the absolute time range; see [Lesson 04](04-what-encryption-hides.md). Do not assume the loopback/high-port live collection automatically produces TLS logs in a remote sensor.

Technical references: [TLS 1.3 RFC 8446](https://www.rfc-editor.org/rfc/rfc8446.html), [curl certificate verification](https://curl.se/docs/sslcerts.html), [Wireshark TLS display filter reference](https://www.wireshark.org/docs/dfref/t/tls.html).
