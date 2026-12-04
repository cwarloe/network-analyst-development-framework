# First Hunt — follow a DNS error

**Situation.** A teammate saw several name lookups fail and asks whether the client could reach its DNS server. Use a short packet capture to give the teammate an answer they can act on.

Use the Wireshark DNS sample from the [Security Onion setup guide](../lab/security-onion-setup.md#verify-the-first-import). If it is already in your lab, open its import results. Otherwise, upload it from **Grid** and follow the completion link. Keep the import filter from that link in the query. The capture is from **March 30, 2005 UTC**.

## Find one exchange

1. In **Hunt**, show the DNS results with the filter below. If the result link already supplied an `import.id` filter, combine it with this filter using `AND` and replace any existing grouping clauses. Check that the returned timestamps are inside the capture window.

   ```text
   event.dataset:zeek.dns | groupby dns.query.name
   ```

2. Pick a name that appears more than once. Compare the grouped count with individual rows under **Events**. Expand a row to find `dns.query.name`, `dns.query.type_name`, `dns.response.code_name`, `source.ip` and `destination.ip`. Keep the scope in mind when interpreting the count.
3. Narrow the search to `zeek.dns` records with a response of `NXDOMAIN`. Pick one matching row. Write what evidence would distinguish a DNS answer about a name from a DNS server that never responded. Save the row's timestamp and `log.id.uid`.
4. Keep the import filter and time range. Search for the copied `log.id.uid` with its value in quotes and remove the DNS-only dataset filter. Compare the `zeek.dns` and `zeek.conn` records. Check the addresses and ports, then identify what each dataset adds.

## Hand off your finding

Write a short note with the client, the resolver, the queried name, the actual response and one limitation. Include the query and timestamp that another analyst could use to find your evidence. Suggest one next check if the teammate needs a conclusion beyond this exchange.

If you had to repair a search, record what changed the result. For example, was the issue the original capture time, a field name, or the difference between a group and an event? Bring that single sticking point to the [ATF tutor](../atf/gap-repair.md) for focused practice.

After you write your note, compare with the [reviewer guide](dns-first-hunt-reviewer.md). Continue with [Investigation 06](06-application-investigation.md), where you decide which observations distinguish several reported failures.
