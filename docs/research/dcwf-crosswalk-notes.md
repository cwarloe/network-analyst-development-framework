# DCWF alignment — bounded external crosswalk

2026-12-03 · Preliminary; no qualification or full-role coverage claim.

Machine-readable artifact: [32 selected historical task/KSA mappings](data/dcwf-511-historical-crosswalk.csv). Every row identifies its source edition, page, role, statement ID, source priority, paraphrased requirement, related NICE v2.2.0 IDs (conceptual relationship, not formal equivalence), CTA leaf IDs, task classes, existing materials, scope/gap and version-verification status. The 13 core task rows cover the core tasks on p. 6 of the October 2020 federal 511 career pathway; the other rows are selective. "Represented" means design representation, not demonstrated competence; "partial" means bounded treatment; "gap" means proposed/not built; "excluded" means deliberate scope choice. No completeness percentage is meaningful.

## Provenance and scope

- [Official DCWF 5.2 announcement, July 7, 2026](https://www.cyberworkforce.mil/Department-Cyber-Workforce-Framework/Announcements/Announcements-Display/Article/4558202/dcwf-version-52/) names two added work roles and universal core knowledge 7111 (zero trust principles).
- [Official tool listing](https://www.cyber.mil/dod-workforce-innovation-directorate/dod-cyber-workforce-framework/dcwf) exposed a 5.1 listing; its actual download and the complete 5.2 statement export were not obtained. Do not treat historical IDs or source priorities as verified 5.2 records. 7111 is a candidate for ATF context on identity, access and network evidence; role-level mapping remains unverified.
- [Federal 511 career pathway, October 2020](https://dl.dod.cyber.mil/wp-content/uploads/ccp/pdf/511-Cyber-Defense-Analyst-Career-Pathway.pdf), pp. 6, 8–10 inspected. This is an older federal pathway based on NICE, not the current DCWF export; its terminology is retained as historical reference.
- [R007 NICE v2.2.0 mapping](R007-nice-role-mapping.md) remains the verified local source for NICE Defensive Cybersecurity. Related IDs in the CSV are drawn from it; mapping to current DCWF is not established.
- 511 Cyber Defense Analyst is the primary role. 443 Network Analyst belongs to the Cyberspace Effects workforce element (see [official rotational opportunities](https://dowcio.war.gov/Portals/0/Documents/Cyber/CohortRotationOpportunityDescriptions_V7.pdf)); do not assume full defensive role equivalence. Select packet/traffic analysis knowledge only after retrieving its actual statements. 441 Network Operations Specialist, 463 Host Analyst, 521 infrastructure support and 531 incident response are adjacent evidence/role-interface references; no statement-level mappings asserted.

## Design consequences

1. Prioritize ATF audit of source/destination and flow direction, identity/directory context, IDS signature interpretation (not signature creation), metadata/application attribution and visibility limits. Link each to a real indexed artifact and an analyst decision; don't import KSA definitions as a course.
2. Preserve TC3's whole-task structure. Its pilot can sample alert validation, correlation, benign/concerning discrimination, source attribution, evidence requests, handoffs and revision. It does not sample full 511 performance.
3. Trend analysis, continuous monitoring and daily summaries remain a substantive gap: develop TC5 persistent dated evidence and shift handoffs after the pilot.
4. Do not expand NADF into vulnerability management, control assessment, compliance or operational response without scope approval. R007 distinguishes undecided boundaries from deliberate exclusions.
5. Obtain official 5.2 exports of roles 511 and 443 and selected adjacent role statements, retain source/version and compare IDs, wording, and core/additional status. Reconcile rather than overwrite historical IDs. Audit ATF concept-level coverage only after that step. No practitioner validation, official qualification mapping or independent agent review was performed.

See [CTA](2026-12-03-cognitive-task-analysis-4cid.md) and [task classes](2026-12-03-4cid-task-class-blueprint.md). No new governance requirement.
