# The capture lab

Every capture this project ships is generated here and validated before it is used.

## No existing lab? Rent one private Import node

Candidate installation path, not yet tested end to end. Prefer the learner's existing authorized Security Onion lab when available. This is an access fallback, not a cloud-administration lesson.

- Candidate: [Contabo Cloud VPS 6](https://contabo.com/en/pricing/), 6 vCPU, 12 GB RAM, 200 GB SSD (choose SSD rather than the smaller NVMe option), advertised $7.20/month base when reviewed 2026-12-03. Check actual regional price, renewal, custom-image storage add-on, ISO size limit, and cancellation before ordering. Target under $15/month all-in, not a verified total. The official [Import requirements](https://docs.securityonion.net/en/3/main/first-time-users/) are x86-64, 2 cores, 4 GB RAM and 100 GB storage minimum. No paid provisioning without explicit approval.
- Use the official [ISO and signature verification instructions](https://docs.securityonion.net/en/3/main/download/). Contabo's [custom image workflow](https://docs.contabo.com/docs/servers-hosting/images/) accepts x86-64 ISO images with VirtIO storage/network drivers; actual ISO acceptance, boot and installation remain untested. Use a fresh disposable server only; reinstall erases its disk. Restrict cloud ingress to the learner's authorized source IP or private access before setup, use unique credentials, and never expose Elasticsearch or management ports to the public internet.
- Complete the normal [installation](https://docs.securityonion.net/en/3/main/installation/) and [configuration](https://docs.securityonion.net/en/3/main/configuration/) wizard using Import, then verify browser login and restricted analyst access. Do not patch the installer or automate its prompts. Network installs on generic Linux are [unsupported](https://docs.securityonion.net/en/3/main/network-installation/).
- Import one existing NADF capture via Grid or the supported [so-import-pcap](https://docs.securityonion.net/en/3/main/so-import-pcap/) utility. Confirm Hunt finds the original timestamps, verify actual Zeek/Suricata indexed fields and responsiveness, reboot and check persistence, then document the exact successful steps and all charges. Use the exercise [below](#from-augmented-soc-to-actual-indexed-evidence). No live ingestion is required for these capture-based exercises.
- Official cloud-image fallback: [AWS](https://docs.securityonion.net/en/3/main/cloud-amazon/), [Azure](https://docs.securityonion.net/en/3/main/cloud-azure/), [Google Cloud](https://docs.securityonion.net/en/3/main/cloud-google/). Compare actual marketplace and infrastructure fees; stop/deallocate when idle, retain storage only as needed.

Reuse existing provisioning tools if needed: [Contabo Terraform provider](https://github.com/contabo/terraform-provider-contabo) and [official AWS Terraform examples](https://github.com/Security-Onion-Solutions/securityonion-cloud/tree/master/terraform/aws). The latter README targets Security Onion 2, uses 4 CPU/16 GB by default and includes VPC traffic mirroring; it is not a validated Security Onion 3 Import template. Do not run it as-is. Security Onion 2.4 reached EOL October 1, 2026 ([release notice](https://blog.securityonion.net/2026/09/security-onion-330-now-available.html)). No fully unattended Security Onion 3 setup verified; an April 2026 [upstream discussion](https://github.com/Security-Onion-Solutions/securityonion/discussions/15801) specifically says automated installs were unsupported for 2.4.211. Start with the provider UI and official wizard, not Terraform; automate only repetitive steps after a successful pilot. No custom appliance distribution, stored learner secrets or managed hosting.

## Why not just download a public dataset

[R004](../docs/research/R004-pcap-and-telemetry-sourcing.md) worked out which public corpora can lawfully be republished under this repository's license. The answer is: some of them, with citations. That research stands and those sources are still the right choice for lesson 07, where realistic attack traffic matters more than control.

For lessons 02, 03 and 04 — normal behavior, expected shapes, baselines — generating the traffic is simply better:

- **Ground truth is known.** The lesson can state what happened because the lab made it happen. An incidental public capture does not come with a correct answer.
- **The files are tiny.** Twenty packets instead of a gigabyte.
- **No license surface at all.** Nothing to cite, nothing to re-verify, nothing that changes terms next year.
- **A learner can regenerate them** and watch the same behavior occur live, which no downloaded file allows.

The traffic is real. Real sockets, real DNS resolvers on the public internet, a real TLS stack negotiating real ciphers. Nothing is synthesised packet by packet. What the lab controls is the *situation*, not the protocol behavior.

## The standard a capture has to meet

**A capture is usable if the tools a learner will point at it can read it. All of them.**

1. **Checksums must verify**, computed by the validator itself rather than asked of a tool. See below for why that distinction is not pedantry.
2. **Wireshark must dissect it cleanly** — the protocol is recognized, no malformed packets.
3. **Zeek must parse it into logs** — a DNS capture produces a `dns.log`, a TLS capture produces `ssl.log` and `x509.log`, and the fields an analyst would pivot on are populated.

The validator asserts on Zeek's **native** field names (`id.orig_h`, `conn_state`) because it runs Zeek directly. That is deliberate and should not be "corrected" to the Security Onion names — those are produced later, by the Elasticsearch ingest pipeline, which the validator does not run. The lessons use the Security Onion names because that is what an analyst searches; see [`lessons/field-names.md`](../lessons/field-names.md).

The second check is the one that decides. The target environment for this material is Security Onion with the Elastic stack, where analysts work in Hunt and Kibana against Zeek logs and only pivot to the packets when the logs raise a question. A capture that Wireshark renders beautifully but Zeek will not parse is **invisible** in that workflow. It teaches nothing, because nobody would ever find it.

This applies regardless of where a capture came from. A file pulled off a production tap that Zeek chokes on is a bad file for training purposes. Real is not the standard; **ingestible and correctly interpreted** is the standard. Begin with the end in mind: the end is a searchable log in Kibana.

Anonymization has to respect this too. Rewriting addresses is fine; rewriting them into something Zeek then misreads is not. That is why the rewriter recomputes checksums rather than leaving them stale, and why validation runs after anonymization rather than before.

## The captures

| File | Lesson | What it contains | Stable across runs? |
|---|---|---|---|
| `02-conversation.pcap` | [02](../lessons/02-reading-a-conversation.md) | Two TCP+HTTP conversations, one `200` and one `403`, full handshake to teardown | Yes |
| `03-dns.pcap` | [03](../lessons/03-names-and-expectations.md) | Eight live lookups against `1.1.1.1` — CNAME chains, TTL asymmetry, AAAA, and a NOERROR/no-answer response | **No** |
| `04-tls.pcap` | [04](../lessons/04-what-encryption-hides.md) | One TLS 1.2 and one TLS 1.3 handshake from a client that offered both identically | Shape yes, certificate dates no |
| `06-failures.pcap` | [06](../lessons/06-when-it-breaks.md) | Four faults: refused, dropped, reset mid-transfer, slow-but-correct | Yes |
| `06-fragmentation.pcap` | [06](../lessons/06-when-it-breaks.md) | A DNS query too large for the path MTU, fragmented by the real stack | Shape yes, `ip.id` no |
| `07-suspicious.pcap` | [07](../lessons/07-when-its-suspicious.md) | Two shape-identical beacons, a tunnelling-shaped DNS stream, one bulk upload | Mostly — connection counts can vary by one |

Total: about 128 KB.

`03-dns.pcap` is the one that genuinely drifts, because it queries the real internet. Regenerate it and you will get different addresses, different TTLs, and possibly a different cache node answering — which is exactly what [lesson 03](../lessons/03-names-and-expectations.md) is about, but it does mean the specific values quoted in that lesson will no longer match the file. If you regenerate, reread the lesson against the new capture and update the numbers.

`04-tls.pcap` regenerates its certificate each run, so the validity window moves. The handshake structure — which messages are visible in 1.2 and which vanish in 1.3 — does not.

Client source ports are pinned for exactly this reason: the lessons quote port numbers, and ephemeral ports would otherwise change on every run.

## Running it

```bash
# generate (needs root for tcpdump, and outbound DNS for lesson 03)
sudo python3 lab/generate-captures.py assets/pcaps

# validate -- must pass before anything is committed
python3 lab/validate-captures.py assets/pcaps

# check every relative link in the repository still resolves
python3 lab/check-links.py
```

`validate-captures.py` exits **1** when a check genuinely fails and **2** when zeek or tshark are missing, because those are different situations. A missing tool means *this machine cannot verify the captures*, which says nothing about the captures. Only the checksum column runs without external tools — it is pure Python and works anywhere, including Windows.

Both checks run automatically on every pull request via [`.github/workflows/checks.yml`](../.github/workflows/checks.yml), which pins the `zeek/zeek:7.0.4` container — the same version the captures were validated against, so a red build means a real regression rather than a version difference.

`validate-captures.py` finds Zeek on `PATH`, at `$ZEEK`, or in the usual install prefixes, and prints the Zeek and tshark versions it used before running. If a check ever disagrees between two machines, those two lines are the first thing to compare.

Requirements: `tcpdump`, `openssl`, `python3`, `tshark`, and — for the check that counts — `zeek`.

The validator looks for `zeek` on `PATH` and then at `/opt/zeek-install/bin/zeek`. If Zeek is missing it says so and fails, rather than passing quietly on the Wireshark half alone. A green Wireshark check with no Zeek check is not a pass.

Zeek is not in the Ubuntu repositories. Install it from the [official packages](https://zeek.org/get-zeek/), or build from source if your network policy blocks the package repository:

```bash
git clone --recursive --depth 1 --branch v7.0.4 https://github.com/zeek/zeek.git
cd zeek && ./configure --prefix=/opt/zeek-install --build-type=Release \
    --disable-zeekctl --disable-auxtools
make -j"$(nproc)" && make install
```

Build dependencies on Ubuntu: `cmake make g++ bison flex libpcap-dev libssl-dev zlib1g-dev python3-dev swig`. It takes a while.

The generator produces DNS by querying `1.1.1.1` live, so lesson 03's capture differs slightly every run: different addresses, different TTLs, different cache nodes answering. That is a feature. The lesson is about what varies legitimately, and a regenerated capture demonstrates the point rather than describing it. If you regenerate it, the specific values quoted in [lesson 03](../lessons/03-names-and-expectations.md) will no longer match, and the lesson text needs updating to whatever the internet said that day.

The HTTP and TLS captures are deterministic in shape and safe to regenerate.

## What gets rewritten

Loopback captures are rewritten into RFC 5737 documentation ranges so they read as a conversation between two hosts:

| | |
|---|---|
| Client | `192.0.2.10`, MAC `00:1c:42:1a:2b:3c` |
| Server A | `198.51.100.20` |
| Server B | `198.51.100.30` |
| Ports | `8080` → `80`, `8443`/`8444` → `443` |

Addresses, ports and MACs change. Timing, sequence numbers, payloads, TLS records and protocol behavior do not. IP and TCP checksums are recomputed so the result verifies clean.

The DNS capture is not rewritten. It was taken on a real interface whose address is already in `192.0.2.0/24`, and the resolvers in it are public infrastructure.

## The impairment captures — needs a machine you have root on

`06-latency.pcap` and `06-loss.pcap` do not exist yet. They are the packet loss and induced latency [lesson 06](../lessons/06-when-it-breaks.md) declares as gaps, and producing them needs `NET_ADMIN` and the `sch_netem` kernel module — neither available where the rest of this lab was built.

[`generate-impairment.py`](generate-impairment.py) produces them. It is deliberately a separate script so the main generator never fails on a machine without netem.

```bash
sudo python3 lab/generate-impairment.py
```

**It has to be Linux.** Network namespaces, veth pairs and netem are kernel features, and there is no Windows or macOS equivalent that produces these captures. **WSL2 does not work either** — the stock WSL kernel is built without `sch_netem`, so `tc qdisc add ... netem` fails with *"Specified qdisc not found"*. Closing that needs a custom WSL kernel build, which is more work than the captures are worth. Any ordinary Linux box or a small cloud VM does it; Ubuntu images ship netem by default.

The script checks the platform first and says all of this rather than failing obscurely.

**You do not need zeek or tshark to produce them.** Generate, commit, push — CI runs the full gate. Installing Zeek locally just to check your own captures is a waste of an afternoon.

**What it touches: nothing of yours.** All traffic runs between a veth pair with one end inside a dedicated namespace called `nadf-lab`. Real interfaces, routes and firewall rules are never modified, and the namespace is torn down on exit including on error or Ctrl-C. If a namespace by that name already exists it refuses to run rather than clobbering it.

It checks its prerequisites before building anything, so on a machine without netem it prints what is missing and exits without creating a namespace.

If netem is missing on Debian or Ubuntu:

```bash
apt-get install linux-modules-extra-$(uname -r) && modprobe sch_netem
```

The two cases:

| Capture | Impairment | What it should show |
|---|---|---|
| `06-latency.pcap` | `netem delay 200ms 20ms distribution normal` | A 200 ms gap **in the handshake** — SYN to SYN-ACK — not between request and response |
| `06-loss.pcap` | `netem loss 12%` on a 40 KB transfer | Retransmissions and duplicate ACKs |

The latency case is the one worth having. Lesson 06 already teaches a four-second delay that is entirely the application's fault, with the network delivering in 0.2 ms. This is the counterpart: the same user complaint, with the delay genuinely in the path. Put side by side, the discrimination is visible in one field — where the gap falls.

Addresses are `192.0.2.10` for the client and `198.51.100.60` for the server, matching the rest of the captures, so no rewriting is needed. Checksum offload is disabled on both veth ends and `fix_checksums()` runs anyway, for the reason recorded above.

### Exact steps

On any Linux box or small cloud VM, from a clone of this repository:

```bash
# 1. prerequisites (Debian/Ubuntu; skip what you already have)
sudo apt-get update && sudo apt-get install -y iproute2 tcpdump python3
sudo apt-get install -y linux-modules-extra-$(uname -r)   # only if netem is missing
sudo modprobe sch_netem

# 2. confirm netem exists -- prints nothing and exits 0 if it is there
sudo tc qdisc add dev lo root netem delay 1ms && sudo tc qdisc del dev lo root

# 3. generate
sudo python3 lab/generate-impairment.py

# 4. check the two files appeared, and that they are not empty
ls -la assets/pcaps/06-latency.pcap assets/pcaps/06-loss.pcap

# 5. commit and push -- CI runs the full gate
git add assets/pcaps/06-latency.pcap assets/pcaps/06-loss.pcap
git commit -m "lab: add the impairment captures"
git push
```

If step 2 fails with *"Specified qdisc not found"*, netem is genuinely absent and step 1's module install did not take. Do not proceed — the script will refuse anyway.

**Then tell me it is pushed.** I do not need anything else. `EXPECTED` in [`validate-captures.py`](validate-captures.py) already carries provisional entries for both files, deliberately loose because under heavy loss the transfer may not complete. I will tighten them against what the captures actually contain, then write the two cases into lesson 06 and remove the declared gap from the lesson and the roadmap.

If anything in the run looks odd — a warning, a namespace that would not tear down, a capture that seems too small — paste the terminal output rather than summarising it. The script prints what it did at each stage.

## Sourcing real adversary traffic for lesson 07 — needs a normal connection

[Lesson 07](../lessons/07-when-its-suspicious.md) runs on lab-generated shapes and says so in its own text. Reworking it against genuine captured intrusion traffic is the natural next version, and the blocker is not the download.

**[R004](../docs/research/R004-pcap-and-telemetry-sourcing.md) requires re-reading the source's current terms page before any capture ships, and every cleared source of adversary traffic is unreachable from this build environment.** Asserting a licence position from a page nobody can open is the exact failure that record exists to prevent. From an ordinary connection the verification takes minutes.

**Be clear about the size of this.** It is not a drop-in file swap. Lesson 07's argument rests on three behaviours — a regular beacon, a high-rate DNS channel, and a bulk upload — converging on **one domain**, with a second shape-identical beacon that does not. Real captured traffic will not have that structure to hand. The lesson gets rebuilt around whatever the real data actually shows, which may be a better lesson or a differently-shaped one.

### Exact steps

1. **Open the specific dataset page**, not the site FAQ. CIC's IDS2017 family is R004's primary cleared source; Stratosphere/CTU-13 is the moderate-confidence alternative for botnet and beaconing traffic.
2. **Complete R004's pre-flight**, which is five items and lives in [that record](../docs/research/R004-pcap-and-telemetry-sourcing.md#before-shipping-any-capture-file). Item 2 is the one that actually needs you: confirm the redistribution grant appears on **the dataset's own page**, not only in a site-wide FAQ. R004 flags this as unverified.
3. **Copy the operative licence sentence verbatim**, plus the page URL and the date you read it. Paste it to me. This is the single thing I cannot obtain.
4. **Copy the required citation** — CIC asks for the dataset *and* its research paper.
5. **Download** whichever file the page describes as containing the activity you want.
6. **Do not trim it yourself.** Send me the filename, its size, and the dataset page URL, and I will work out which excerpt teaches the point. Trimming to the smallest useful excerpt is R004 item 5 and it needs to be driven by what the lesson needs.
7. **If the file is too large to hand over**, run `capinfos <file>` and `tshark -r <file> -q -z conv,tcp | head -40` and paste both. That is usually enough for me to pick a window, after which you can cut it with `editcap -A <start> -B <end>`.

### What I need from you, minimally

The licence sentence, its URL, the date read, the required citation, and enough of the capture's shape to choose an excerpt. With those five things I can do the rest: trim, check for residual identifiers, run the validation gate, rewrite the lesson, and record the citation in it.

Without the first three, nothing ships — that is R004's rule, not a preference.

## Checking the lessons against the tools

`check-lesson-commands.py` runs every `tshark` and `zeek` command printed in a lesson and compares the block underneath it against what the command really produces.

```
$ python3 lab/check-lesson-commands.py
9 commands ran, 0 failed, 3 output blocks not machine-checkable
```

It exists because an adversarial re-read found five defects in the lessons and **four of them were the same mistake**: a claim about what a tool shows, written from memory instead of from a run. A `connection.history` column holding packet counts. A frame listed with five records where the capture has six. A command printing output that command cannot produce.

Two checks per command:

- **runs** — exits 0 and produces something. Catches a renamed field, a moved capture, a filter that stopped parsing between tshark versions. For `zeek`, which prints nothing, the logs it writes are the output.
- **matches** — every value shown in the block underneath really appears in the command's output. Prose words are dropped, so an annotated block still gets its data checked.

**The adjacency rule, and its limit.** Only a block sitting directly under the command with nothing in between is treated as that command's output. A block separated by prose is usually something else — a Security Onion view of the same data, an aggregate, a reformatted summary — and guessing would produce false failures on lessons that are perfectly correct. Those are reported as not checkable and counted, rather than passed over silently.

So this would **not** have caught the worst of the five defects in the form it originally shipped, because a paragraph sat between the command and the block it was wrong about. It catches that defect now, because fixing it moved the output under its own command. That is the honest scope: it locks in correctness rather than discovering it, and it makes drift after a capture is regenerated impossible to miss.

Verified against three seeded defects before it was committed: a wrong value in an output block, a field name that does not exist, and a stale value left behind after a capture changes. All three fail the check.

## Adding a capture

1. Add a generator function to `generate-captures.py`.
2. Add an entry to `EXPECTED` in `validate-captures.py` naming the Zeek logs it must produce and the fields that must be populated.
3. Run both. If validation fails, the capture is wrong — fix the capture, not the expectation.

### Why the checksum check does its own arithmetic

The first time CI ran, it failed on `03-dns.pcap`: sixteen packets with bad UDP checksums. The same file had passed locally minutes earlier.

Neither machine was lying. **tshark 4.2.2 reported every UDP checksum in that file as good; tshark 4.0.17 reported every one as bad.** Computing them by hand settled it — the 4.0.17 verdict was correct and the file was genuinely defective. The DNS capture is the only one taken on a live interface rather than loopback, and it was the only one that never went through the rewriter, so nothing had ever recomputed its checksums.

Two things came out of that, and both are now in the code:

- `fix_checksums()` runs over the DNS capture, so live-interface artifacts do not ship.
- The validator computes checksums itself instead of asking tshark. A gate that trusts one tool's verdict is only as strong as that tool's version, and arithmetic does not have versions.

It is worth noticing what nearly happened. A defective file passed a green local check for several hours because the tool consulted happened to be wrong about it. That is the same failure the lessons keep pointing at — a confident, correct-looking answer to a question the instrument could not actually settle.

The gate has already earned itself three times. It caught a `403` response advertising `Content-Length: 43` for a 44-byte body, and it caught plaintext HTTP mapped to port 443, which made Zeek run the SSL analyzer and log a protocol violation that was an artefact of the anonymization rather than anything in the traffic. Both would have shipped as "looks fine in Wireshark."


## From Augmented SOC to actual indexed evidence

Optional transfer exercise after TC3. Do not read Lesson 06's worked solution before the first attempt if the capture is unfamiliar. This is an additional practice task, not a calibrated transfer assessment.

**Ticket:** Several users report that a finance application is unreliable. Some requests hang, others fail immediately, and some eventually complete. A colleague wants to route every ticket to Network Engineering. You have one capture from the client-side observation point. Determine whether a single explanation fits the evidence; prepare a bounded handoff with next evidence requests and an appropriate owner or owners. No relevant destination, peer group, or fault classification is supplied. Do not invent host ownership or root cause where the evidence cannot establish it.

1. Download the existing [06-failures capture](../assets/pcaps/06-failures.pcap) using GitHub's download control. It contains real lab-generated socket traffic, not production traffic or actual intrusion evidence. See the validation notes above.
2. Use a dedicated, authorized Security Onion lab/Import installation, **not a production SOC**. In the [Grid page](https://docs.securityonion.net/en/3/main/grid/), upload the capture using the supported PCAP import feature. See the official [PCAP testing and import guidance](https://docs.securityonion.net/en/3/main/pcaps/). Import runs the sensor/indexing path and preserves the original event times; use the import's result link or original capture time range, rather than today's date. No special installation or production changes are part of this exercise.
3. Start with indexed evidence in Hunt. Identify available datasets, client flows and relevant time range yourself. Inspect connection behavior and protocol metadata; look at packets only to resolve a question that indexed evidence cannot answer. Before a discriminating search, write what you expect to see and what would change your explanation. Record the query, source fields and result. Keep the original assessment.
4. Write a concise handoff that identifies observations, distinguishes possible mechanisms, explains residual uncertainty and routes follow-up. Ask a reviewer to challenge your reasoning using only the initial evidence. Revise and preserve both versions. Only afterwards compare with [Lesson 06](../lessons/06-when-it-breaks.md). If you have already worked that lesson, treat this as real-tool practice, not an unfamiliar transfer task.
5. Record which fields actually appeared, which differed from the simulator, and whether a missing event was caused by time, ingestion, or another limitation. Compare field mappings with [the version-specific reference](../lessons/field-names.md). Share only non-sensitive synthetic-lab work with the reviewer, not employer records.

**Next variation:** [07-suspicious capture](../assets/pcaps/07-suspicious.pcap) contains lab-generated traffic with suspicious-looking and benign-looking shapes. Use it to practice competing explanations against real sensor output; it is not a genuine intrusion capture. Do not expect the simulator's synthetic identifiers or specific counts to match either file.

The captures exist and their prior Zeek/Wireshark validation is documented above. This new exercise has not been run through an actual Security Onion 3.2 ingest in this consultation; actual fields and alert output depend on the installed pipeline and rules. A genuine public intrusion capture still needs current source/license and ingestion checks. The [roadmap](../ROADMAP.md) retains that boundary.
