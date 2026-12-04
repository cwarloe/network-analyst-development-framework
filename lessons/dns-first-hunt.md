# First Hunt — follow a DNS error

A teammate saw several name lookups fail and asks whether the client could reach its DNS server. Use your Security Onion Console to answer for one exchange.

## Open your import

Download the [Wireshark DNS sample](https://wiki.wireshark.org/uploads/__moin_import__/attachments/SampleCaptures/dns.cap) and rename it to `dns.pcap` if the picker expects that extension. In **Grid**, expand the **Import** node, choose **Upload PCAP/EVTX**, upload this file by itself, and open the completion link. If you've already imported it, reuse its result link. The [import and scope guide](security-onion-groupby-primer.md#import-and-recover-the-scope) covers SSH and the optional setup guide.

Open **Hunt** using the import's query scope. Copy the `import.id` clause from the result into Hunt if you opened it separately. If Hunt shows **Last 24 Hours**, set an absolute range from **March 30, 2005 at 00:00 UTC** to **March 31, 2005 at 00:00 UTC**, converting if the console shows local time. Run the import-only query if you need to check that events are visible before filtering.

## Follow one exchange

1. Replace `<IMPORT_ID>` with the value from your result link. Run this search in Hunt:

   ```text
   import.id:"<IMPORT_ID>" AND event.dataset:zeek.dns | groupby dns.query.name
   ```

   The 3.4.0 worked run returned **19 DNS events**. Open **Basic Metrics** for the charts and **Group Metrics** for the counts by name. A count of three says three indexed documents were grouped under that name within this search. It says nothing by itself about whether any lookup succeeded. In **Events**, expand an individual row with its left arrow. Find `dns.query.name`, `dns.query.type_name`, `dns.response.code_name`, `source.ip` and `destination.ip`.
2. Narrow to one DNS response type. Keep the same time range and replace the grouped search with:

   ```text
   import.id:"<IMPORT_ID>" AND event.dataset:zeek.dns AND dns.response.code_name:NXDOMAIN
   ```

   Expand one result. Record its timestamp, the lookup name, the addresses and ports, and `log.id.uid`. What does receiving a DNS response tell you about reachability during this exchange?
3. Copy that row's Zeek ID into the search below. Keep the same import and time range. Leave out the DNS-only dataset filter so the related connection can appear.

   ```text
   import.id:"<IMPORT_ID>" AND log.id.uid:"<ZEEK_UID>"
   ```

   The worked pivot returned a `zeek.dns` row and a `zeek.conn` row with the same ID. Compare the tuple and timestamps. One gives the question and answer. The other describes the observed conversation. If you need to see the response on the wire, open **Actions → PCAP** on an eligible row and look for the client request and resolver reply. Use the original file if the PCAP action is unavailable.

## Hand off your finding

Write a short note with the client, resolver, queried name, observed response and one limit to your claim. Include the query and timestamp so another analyst can find the evidence. Suggest one next check if the teammate needs an answer beyond this exchange.

If you had to repair your search, record the first change that made it work. If you can find a reply but cannot explain what its code means, bring that protocol question to [ATF gap repair](../atf/gap-repair.md). If the concern is a wrong name on a workstation, ask what endpoint evidence would show which application or system resolver supplied it.

After you write your note, compare it with the [reviewer guide](dns-first-hunt-reviewer.md). Continue with [Investigation 06](06-application-investigation.md), where you choose which evidence to collect.
