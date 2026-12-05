# Research brief: InkParse digitization efficacy (Public / redacted)

## Question

How effective is InkParse—a mobile-friendly, human-in-the-loop OCR system for handwritten jewelry intake cards—at reducing transcription time while preserving acceptable accuracy and economic ROI relative to fully manual entry?

## Setting (Public redaction rules — mandatory)

- **Do not name the client.** Refer only to “a U.S. specialty jewelry retailer” or “the study site.” This anonymization is intentional for the Public release (Internal/Client drafts may name the site).
- **Do not name the city/state** beyond “southwestern United States.”
- **Do not reproduce customer PII** from intake cards (names, phone numbers, verbatim personal instructions).
- Workflow framing: associates transcribe physical intake cards into **business-management software on mobile tablets during downtime / end of shift**—not live point-of-sale checkout. ERP/POS may be mentioned only as downstream systems of record.
- System description may remain: browser-based InkParse UI; multimodal extraction; human review before save.
- Schema (six fields): Client Name, Phone Number, Date, Date Promised, Instructions / Article Details, Price — describe the schema without quoting real card contents.

## Authorship (preserve on the title page)

- Sole author: Adam Torres (Actriant Research Lab).
- Access: **Public**. Manuscript and release date: **13 November 2026**.

## Design constraints for the manuscript

- Frame as an Actriant Research Lab empirical evaluation / case study of solution efficacy (not a sales brochure).
- Primary evidence is the paired control vs experimental timing study on 258 audited corpus cards, plus the audited accuracy summary and evaluation protocol.
- Both participants used **mobile devices** of the same device class; **typing speed was accounted for** procedurally.
- Keep claims tied to measured means: control ≈ 63.6 s, experimental ≈ 26.1 s, ≈ 59% speed improvement; record-level system accuracy ≈ 96.5% (9 major corrections / 258); field accuracy ≈ 96.2% excluding novel date-promised formats.
- **Mandatory clarifications (from the experimental log):** 258 vs 248 token gap; 9 major record errors vs 125 field marks; 69/70 novel date-promised misses; interrupted=false on 516 rows as a limitation; paired t-test / 95% CI; simplified 50k extrapolation caveats.
- LaTeX: `H_{\mathrm{HITL}}` etc.; no unresolved refs; no bibliography placeholder notes.
- Public tone: efficacy methods paper for lean operations teams; no client marketing.

## Desired contribution

A clear **Public** efficacy verdict with customer identity redacted, formulas recomputable from aggregated logs, and methodology gaps stated transparently.
