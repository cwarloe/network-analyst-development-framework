# D2.1 reviewer guide — When DNS answers change

Keep this separate from the learner's initial [D2.1 task](dns-answer-variation.md). This is formative guidance, not a scored rubric or proficiency instrument.

## Prepare and verify the lab

Use an authorized analyst workstation (Windows or Linux) with Wireshark already installed, learner access and Python 3 if using the [setup script](../lab/prepare-dns-vm.py). Copy the committed [03-dns.pcap](../assets/pcaps/03-dns.pcap) through an approved file-delivery method. Run the [setup and verify-only steps](../lab/README.md#stage-a-dns-capture-on-a-learner-vm) against a learner-accessible directory. Expected SHA-256: `40fb8f26ecba79a85d6f2e5091a6fc36f392f64330ccebf599aa428a4c0b5000`.

As the learner, open the capture, apply the specified display filters and expand individual answer records. Verify the frame numbers and values below. If the tool or capture is unavailable, repair that before assigning. Verify submission and that a fresh VM or reset starts with the same capture (save learner work elsewhere). Do not embed this guide or answers in the initial learner view. No DNS queries, external targets, configuration changes or administrator access are required.

## Evidence key

Original PCAP decoded directly from Ethernet/IPv4/UDP/DNS packet bytes. All times below are UTC on 2026-08-19; displayed time zone or relative time may differ. All exchanges listed are UDP from client `192.0.2.2` to resolver `1.1.1.1:53`, with the same transaction ID and reversed endpoints in the corresponding reply. All the listed replies have RCODE 0. These values are packet observations, not projected indexed rows.

| Pair (request → reply) | DNS ID | Client port | Reply time UTC | Question |
|---|---|---|---|---|
| 1 → 2 | 0x0624 | 49943 | 05:06:30.493676 | www.github.com A |
| 13 → 14 | 0xe821 | 44030 | 05:06:36.008987 | www.github.com A |
| 5 → 6 | 0xbcb5 | 48078 | 05:06:31.329106 | www.example.com A |
| 7 → 8 | 0x5473 | 58573 | 05:06:31.761868 | www.example.com AAAA |
| 3 → 4 | 0xdd00 | 57856 | 05:06:30.913930 | en.wikipedia.org A |
| 15 → 16 | 0x584b | 49838 | 05:06:36.328996 | en.wikipedia.org A |

### Worked

Frames 2 and 14 differ by 5.515311 seconds. Both contain a CNAME from www.github.com to github.com, TTL 3600 then 1277. Their A records are 140.82.113.3 then 140.82.112.4 with TTL 60 each. The variation does not fit a simple unrefreshed countdown in the same cache; it cannot establish which mechanism caused it.

### Guided

Frame 6 is a reply to an A question and contains IPv4 addresses `104.20.23.154` and `172.66.147.243`, both TTL 300. Frame 8 is a reply to an AAAA question and contains IPv6 addresses `2606:4700:10::6814:179a` and `2606:4700:10::ac42:93f3`, both TTL 300. These are different question types; the grouping by name alone cannot establish that an address record of the same type changed.

### Independent

Frame 4 and frame 16 are 5.415066 seconds apart. Both show en.wikipedia.org CNAME dyna.wikimedia.org, TTL 11342 then 15928. Both show dyna.wikimedia.org A 208.80.153.224 with TTL 180. A simple unrefreshed-cache countdown would predict a lower remaining TTL, not this increase. The address stayed stable. The unchanged resolver IP identifies the observed endpoint, not a physical cache or server instance.

A possible well-bounded handoff: "Frames 4 and 16 reply to the same A question about 5.415 s apart. The CNAME TTL rises by 4586 seconds; the CNAME target and A record remain unchanged. This differs from my single-cache countdown prediction. Fresh data or another cache state could explain it, but the packets do not establish which. TTL increase alone does not substantiate tampering. I would examine authorized resolver cache/refresh evidence or compare authenticated expected records in the relevant service context before deciding whether further investigation is warranted."

Do not require that exact wording. Ask the learner why their proposed next observation would distinguish their explanations. Do not reward an unsupported assertion that the change proves anycast, CDN steering, poisoning or benignness. A DNS reply does not establish an application connection. A response code alone does not establish that all requested data was returned.

## Feedback and revision

Review the initial prediction and handoff against the packet evidence:

- Can the reviewer reproduce the filter and pairs? If not, ask the learner to identify the actual transaction and question type.
- Are TTLs attached to individual records? If confused, have them expand both answer sections and annotate the exact records before revising.
- Does the conclusion exceed the capture? Ask what the resolver endpoint does *not* identify and what source could reveal the missing information.
- Does the next observation distinguish explanations, rather than simply repeat the same query?
- Does the revision name the changed claim and the observation that motivated it?

Preserve the initial and revised work; note whether the learner actually used the tool or only read the provided values. The worked and independent names are different questions in the same recording, so successful performance here is not an unfamiliar transfer result. Schedule a distinct, locally preflighted capture for later practice.

**Validation status:** actual packet values and pinned file hash verified through direct byte decoding; Wireshark/TShark execution, RangeOS/Contabo VM and Moodle submission not exercised in this development environment. No learner trial yet. Use [RFC 9499](https://www.rfc-editor.org/rfc/rfc9499.html) and [Wireshark's DNS field reference](https://www.wireshark.org/docs/dfref/d/dns.html) for terminology and filters.
