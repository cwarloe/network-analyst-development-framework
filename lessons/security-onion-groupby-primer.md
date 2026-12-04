# Working an import in Security Onion

Use your own authorized, isolated, internet-connected Security Onion Import lab. The reference release is **3.4.0**. If you need a lab, the [setup guide](../lab/security-onion-setup.md) is an optional prerequisite. [First Hunt](dns-first-hunt.md) uses a separate DNS sample to demonstrate the workflow before you start a case.

## Import and recover the scope

1. Download the capture named in your lesson. In **Grid**, expand the **Import** node, select **Upload PCAP/EVTX**, and upload the file. Wait for completion and open the result link. Import each capture individually and save its result link so a second capture has its own scope.
2. If you have authorized SSH access, copy the capture to the Import node and run `sudo so-import-pcap /path/on/import-node/capture.pcap` there. Run it once per file and use the result link printed for that file. If the file was already imported, reuse its original scope.
3. Start from the result in **Dashboards**. You can stay there or copy the import filter and time range to **Hunt**. Keep the `import.id` clause in every search, including a new search opened by a context-menu action. If a search starts over, restore that clause before interpreting results.
4. An empty Hunt view may be using **Last 24 Hours**. Set an **absolute** range around the original capture interval listed in the lesson, using UTC or converting the endpoints to the time zone shown by the console. Submit the range and run the import-only query once. If that works, add filters one at a time. If it still returns nothing, reopen the result link and confirm the import completed and the ID, date, and time zone match. An empty search only describes the current search until you've checked these.

## Move from a count to evidence

- Start with the actual `import.id` clause from the result link. Appending `| groupby event.dataset` shows which datasets are present. Copy the dataset value from your lab when you narrow the search. Put filters before the first pipe and join them with `AND`.
- A grouped row counts matching indexed documents with that field value. It does not tell you the number of packets, distinct hosts, or user actions. Multiple fields after one `groupby` give you counts for combinations. A separate `| groupby` makes another table. Missing values may be omitted. The Dashboards reference documents the trailing `*` modifier for including them.
- Use **Events** to inspect individual records. Click the arrow at the left of a row to expand its fields. Use the row's timestamp and an identifier such as `log.id.uid` or the protocol and endpoint/port tuple to make your evidence findable.
- For related Zeek records, search for the row's exact `log.id.uid` in quotes with the same import and time range. Remove any dataset restriction that would hide the related record. If you use **Actions → Correlate**, check the new search's scope and compare the resulting records before linking them.
- If the question depends on packet order, flags, or timing, use **Actions → PCAP** from an eligible event. If the action is unavailable or the stream cannot be retrieved, open the lesson's original capture in Wireshark and find the stream by timestamp and addresses/ports. Record the packet evidence separately from what the indexed event establishes.

[Grid](https://docs.securityonion.net/en/3/main/grid/) · [SSH import](https://docs.securityonion.net/en/3/main/so-import-pcap/) · [Hunt](https://docs.securityonion.net/en/3/main/hunt/) · [Dashboards and OQL](https://docs.securityonion.net/en/3/main/dashboards/) · [PCAP](https://docs.securityonion.net/en/3/main/pcap/)
