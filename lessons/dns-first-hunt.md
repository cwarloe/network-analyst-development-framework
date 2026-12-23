# First Hunt — follow a DNS error (D2.2)

A teammate reports several failed name lookups and asks whether the client's DNS server was unreachable. Your job is to answer for a specific exchange, not diagnose the whole network from one event.

**What you will do:** In an authorized Security Onion lab, locate and correlate indexed DNS and connection evidence, explain what a response establishes, then hand a reproducible finding to the teammate. You will first follow an example, then investigate different evidence yourself.

**Before starting:** You should be able to identify a DNS request and response and distinguish a response code from application connectivity (DNS foundations D1). Allow roughly 25–35 minutes, excluding VM provisioning. If the lab is unavailable, stop and notify the instructor; reading the example alone is not the live exercise.

## Open your import

Open the assigned Security Onion console using the course's approved RangeOS scenario or generic lab link. Sign in with your assigned learner access. Keep the lesson and console open side by side if possible. The instructor should have the [Wireshark DNS sample](https://wiki.wireshark.org/uploads/__moin_import__/attachments/SampleCaptures/dns.cap) imported separately and provide its result link or import scope. Do not import customer or production traffic.

If you are in your own authorized Import lab and the sample is not yet imported, rename it to `dns.pcap` if needed. In **Grid**, expand the **Import** node, select **Upload PCAP/EVTX**, upload the file by itself, and open the completion link. See [Working an import](security-onion-groupby-primer.md#import-and-recover-the-scope).

Open **Hunt**. Start with the `import.id` clause from the result link. Set the absolute range to **March 30, 2005 00:00 UTC through March 31, 2005 00:00 UTC**, converting to the console's displayed time zone. Run the import-only search first; confirm records appear. This is historical traffic, so **Last 24 Hours** will not find it.

If the search is empty, check import completion, ID and dates before doing anything else. An empty search does not establish that there was no traffic.

## Follow one exchange

**Worked example: a name did not resolve.** First predict: if you observe a DNS response saying the name does not exist, what would that tell you about whether a resolver could reply?

1. Run the following, replacing the placeholder with your assigned import ID:

   ```text
   import.id:"<IMPORT_ID>" AND event.dataset:zeek.dns | groupby dns.query.name
   ```

   The recorded 3.4.0 run returned 19 DNS events. Open **Basic Metrics** or **Group Metrics** if useful. A grouped count is a count of matching indexed documents, not proof of successful resolution.

2. Find the later lookup of `grimm.utelsystems.local` in this import:

   ```text
   import.id:"<IMPORT_ID>" AND event.dataset:zeek.dns AND dns.query.name:"grimm.utelsystems.local" AND dns.response.code_name:NXDOMAIN
   ```

   Expand the row at **08:52:25.357 UTC**. The recorded worked run showed an A query, client `192.168.170.56:1711`, resolver `217.13.4.24:53`, UDP, and NXDOMAIN. Find these fields in your own row and copy its `log.id.uid`; the lab assigns identifiers.

3. Keep the import and time scope but remove the DNS-only dataset filter. Search using the UID you just copied:

   ```text
   import.id:"<IMPORT_ID>" AND log.id.uid:"<ZEEK_UID>"
   ```

   The recorded run returned a `zeek.dns` row and a `zeek.conn` row with the same UID, tuple and timestamp. Compare them in your console. They describe the same observed conversation, not two separate DNS transactions.

4. If you need packet-level confirmation, use **Actions → PCAP** on an eligible event or open the original capture in Wireshark. Identify the request and reply. Keep what you observed in the packets distinct from what the logs establish.

**How I would hand it off:** At 08:52:25.357 UTC the imported DNS evidence records an NXDOMAIN reply for an A query from the client to the resolver above. The reply indicates the resolver was able to respond for this exchange; it does not show that all DNS was working, establish why the name was missing, or demonstrate application reachability. I would verify the intended name and resolver context. The actual import scope and UID belong in my evidence annex.

If NXDOMAIN is unfamiliar, pause here: it indicates the queried name does not exist according to the resolution context. It is a response, not a timeout. Other explanations can require additional evidence. See [ATF gap repair](../atf/gap-repair.md) if you need help.

## Try another exchange with help available

The teammate asks whether another failed lookup was also answered. Choose the other `grimm.utelsystems.local` NXDOMAIN event. Before opening it, predict which fields should agree between the DNS and connection records if they describe the same conversation.

Find the event and pivot to its UID. Record the actual values and whether your prediction held. If stuck, return to the worked example, changing only the relevant event selection and UID. Do not copy the example's timestamp, port or UID into your notes.

## Independent investigation

A teammate now asks whether a different failed lookup is enough to declare the resolver unreachable. Choose an NXDOMAIN event for a **different queried name** in the sample. Do not use the worked or guided event.

Work in Hunt without the step-by-step walkthrough. Locate the event, determine what it establishes about a reply, find related connection evidence if present, and compare it with a DNS event that has a different response code (if available in scope). State explicitly if either comparison or correlation is unavailable. Do not widen the import scope merely to obtain a matching result.

### Hand off your finding

Save your first note before looking at the reviewer guide:

- Operational question and one direct answer.
- Exact import scope, absolute time range, search(es), timestamps, query name/type, source and destination addresses/ports, response code, and UID for each cited event, where available.
- A concise description of how you established the relationship between records.
- What the evidence establishes, what it does not, and one next check that could change your assessment.
- Which help you used, if any, and what changed when you repaired a search.

Your reviewer should be able to reproduce your evidence. A screenshot alone is not enough. Do not include credentials or unrelated data. Submit the work product through the course's approved submission method.

After submission, compare your reasoning with the [reviewer guide](dns-first-hunt-reviewer.md). Save a revised note separately, identifying what changed and why.

## Later transfer

In a later session, use a different authorized, unfamiliar DNS import selected by the instructor. The new request is to determine whether the client obtained the requested address and whether the DNS evidence establishes a subsequent application connection. Find the relevant events and deliver the same form of handoff without the worked instructions. If a case was already studied, record the attempt as further practice, not unfamiliar transfer. An example for additional practice is [Lesson 03's capture](03-names-and-expectations.md#open-the-capture-in-security-onion), whose live indexing has not yet been confirmed.

Continue with [Investigation 06](06-application-investigation.md), where you choose which evidence to collect.
