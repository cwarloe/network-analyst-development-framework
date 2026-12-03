# Analyst Technical Fluency (ATF) v0.1
Standalone project staged for transfer into its own repository. **Do not merge this branch into NADF.** Open index.html locally; no dependencies, account, server or external requests are needed. For a static site, publish the project folder as the output directory, after owner approval of visibility and creation of its own repository.

## Purpose
Work backward from SOC evidence to the technical models needed to interpret it. No certifications, administration syllabus, quizzes, scores, required progression, or claims of validated competence. Understand mechanism, evidence, observation limits and interpretation traps. Worked examples precede optional prediction and comparison; there is no answer grading. Track personal friction and revisit on demand.

## Relationship to existing projects
- [NADF assumed knowledge](https://github.com/cwarloe/network-analyst-development-framework/blob/main/docs/assumed-knowledge.md) identifies roughly 35 assumptions, including methodology-first learners with uneven mechanism knowledge. Start with layer, initiator, ports, TCP flags, then HTTP/TLS. NADF already teaches DNS and failure reasoning, so ATF offers narrowly scoped optional reference, not compulsory pre-teaching or duplicates of NADF work products.
- [NADF course](https://github.com/cwarloe/network-analyst-development-framework/blob/main/COURSE.md) owns analytical decisions, alternatives, and evidence plans. Link to it rather than re-create its lessons.
- [Learning Narrative Kit](https://github.com/cwarloe/learning-narrative-kit) owns story-first authoring. ATF concept IDs can be referenced from narratives without changing narrative canon or generation tools.
- [NADF field mapping](https://github.com/cwarloe/network-analyst-development-framework/blob/main/lessons/field-names.md) provides version-specific Security Onion field names. Preserve native vs normalized fields and check actual deployment before operational use.

## Inventory
- NET: Network fundamentals (16 concepts)
- TCP: TCP and UDP (16 concepts)
- DNS: DNS and naming (16 concepts)
- WEB: HTTP and applications (16 concepts)
- TLS: Encryption and certificates (16 concepts)
- PATH: Network infrastructure (16 concepts)
- WIN: Windows behavior (16 concepts)
- LIN: Linux behavior (16 concepts)
- AUTH: Identity and authentication (16 concepts)
- SVC: Enterprise network services (16 concepts)
- FILE: Files and data (16 concepts)
- ZEEK: Zeek and packet evidence (16 concepts)
- SURI: Suricata detection evidence (16 concepts)
- ELK: Elastic, Kibana and ingestion (16 concepts)
- OPS: Normal operational behavior (16 concepts)
240 proposed concept records; 27 initial worked examples; 2 interactive illustrative labs (TCP observation, KQL filtering). The HTML embeds the data and exports it as JSON. The map is also committed separately for editing/reuse; keep the embedded copy in sync until a build step replaces duplication. Priorities are provisional author estimates and domain prerequisites are coarse; no learner data or measured frequency supports them. No real PCAPs, live queries, or detection validation yet.

## Use
Search by concept or observable field. Reveal a model after optionally writing your expected behavior, then compare and save a private observation. The unfamiliar-artifact button surfaces random worked examples not previously recorded. Notes are local browser data (file-origin storage varies by browser); export JSON as backup. No import yet. Never enter operational secrets, customer records or real alert data.

## Next useful work
Run the console with one analyst; observe where their mechanism fails rather than count completion. Replace selected synthetic examples with licensed or generated captures parsed by Wireshark/Zeek, validate schema against installed Security Onion, and add a second surface for transfer. Add concept-level dependencies only when they guide a useful pivot. Keep this lightweight.
