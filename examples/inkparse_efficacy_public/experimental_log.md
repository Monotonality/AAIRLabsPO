# Experimental log: InkParse paired efficacy study (Public / redacted)

Study date context: evaluation protocol v1.2 (October 2026); timing/accuracy export dated 2026-12-05; Actriant manuscript / release date **13 November 2026**.
Site (**Public — redacted**): a specialty jewelry retailer in the southwestern United States (client name and exact locality withheld). Sole Actriant author: Adam Torres.

## Design summary

Paired two-condition study on the same handwritten intake-card corpus:

| Condition | Method | Operator role |
| --- | --- | --- |
| Control | Manual entry; OCR disabled | Types all six schema fields |
| Experimental | OCR-assisted; human-in-the-loop review | Reviews extraction; overwrites errors |

- Corpus labels R1… with **258 paired records** in the audited export (protocol planned up to 261).
- Timing metric: `duration_seconds = submitted_at − opened_at` (application-logged).
- Device class: **both operators used mobile devices** (same device class).
- Typing speed: **accounted for** as a design control (warm-ups, same UI/card order); residual operator differences reported as a limitation.
- Interruptions: telemetry logged **`interrupted = false` on all 516 timed rows**. Treat as a limitation (possible under-flagging), not proof of a quiet shop floor.
- **Public redaction:** do not quote customer names, phone numbers, or other card PII anywhere in the manuscript.

## Speed results (primary efficacy)

| Metric | Control | Experimental |
| --- | --- | --- |
| N | 258 | 258 |
| Mean open→submit (s) | **63.62** | **26.07** |
| Median (s) | 59.3 | 24.9 |
| SD (s) | 21.9 | 10.6 |
| P10 / P90 (s) | 42.3 / 87.4 | 16.2 / 37.7 |

- Speed improvement: **59.0%**.
- Paired win rate: **255 / 258** (**98.8%**); 0 ties.
- Mean paired time saved: **37.54 s** per card.
- **Paired inference:** \(n = 258\), \(\bar d = 37.54\) s, \(s_d = 21.65\) s, paired \(t = 27.85\), two-sided \(p \ll 0.001\), **95% CI [34.90, 40.19] s**.

## Accuracy results

### Record-level vs field-level (do not conflate)

| Metric | Value |
| --- | --- |
| Major corrections | **9** |
| Record error rate | **3.5%** |
| System accuracy | **96.5%** |

Field-level wrong marks (sum **125**; a record may contribute to several fields; these are **not** a second major-error count):

| Field | Marked wrong |
| --- | --- |
| Client name | 8 |
| Phone number | 8 |
| Date | 6 |
| Date promised | 70 |
| Instructions | 10 |
| Price | 23 |

Date-promised: **69 / 70** (98.6%) from novel relative wording vs ISO-8601 validation; **1** residual error (0.4%) excluding that pattern. Field accuracy excl. novel date-promised: **96.2%**; incl. novel: **91.9%**. Post-review acceptability ≈ **99.8%**.

## Cost / ROI and the 258 vs 248 gap

Token totals on **248 of 258** experimental rows with complete token instrumentation:

| Input tokens | Output tokens | Measured API spend | N logged |
| --- | --- | --- | --- |
| 557,267 | 28,850 | **$0.0205** | **248** |

- **Gap:** ten experimental rows lack token telemetry; timing/accuracy still cover 258 pairs. State the denominator when quoting unit cost (~$0.000083 / logged call or ~$0.000079 / audited record using the study convention).

50,000-card planning scenario at Y = $25/hr (illustrative), E = 0.035:

| Quantity | Value |
| --- | --- |
| Baseline hours | ≈ **883.6 h** (~$22,090) |
| Expected HITL hours | ≈ **380.3 h** (~$9,508) |
| Hours saved | ≈ **503.3 h** |
| Gross labor savings | ≈ **$12,580** |
| API cost | ≈ **$4** |

**Caveats:** linear projection; no fatigue/drift; non-major field edits assumed inside measured \(T_e\). Use `\mathrm{HITL}` subscripts in display math.

## Efficacy verdict

Paired mobile HITL OCR cut mean entry time ~59% (95% CI ≈ 35–40 s saved per card) at ~96.5% record-level acceptability, with residual field error concentrated in relative “date promised” language. Unit AI cost is negligible versus labor.
