# Experimental log: InkParse paired efficacy study (Internal)

Study date context: evaluation protocol v1.2 (October 2026); timing/accuracy export dated 2026-12-05; Actriant manuscript / release date **13 November 2026**.
Site (Internal): **Lapidary Arts Jewelry (Plano, TX)**. Sole Actriant author: Adam Torres.

## Design summary

Paired two-condition study on the same handwritten intake-card corpus:

| Condition | Method | Operator role |
| --- | --- | --- |
| Control | Manual entry; OCR disabled | Types all six schema fields |
| Experimental | OCR-assisted; human-in-the-loop review | Reviews extraction; overwrites errors |

- Corpus labels R1… with **258 paired records** in the audited export (`study-entries-20261205.csv`; protocol planned up to 261).
- Timing metric: `duration_seconds = submitted_at − opened_at` (application-logged).
- Device class: **both operators used mobile devices** (same device class; mobile-friendly browser UI).
- Typing speed: **accounted for** as a design control—warm-up cards outside the timed corpus; same UI and card order; residual operator differences reported as a limitation (no unsupported covariate regression).
- Interruptions: telemetry logged **`interrupted = false` on all 516 timed rows**. Treat this as a study limitation (shop-floor interruptions may have been absorbed into duration or under-flagged) rather than proof of a zero-interruption shop.

## Speed results (primary efficacy)

Recomputed from CSV:

| Metric | Control | Experimental |
| --- | --- | --- |
| N | 258 | 258 |
| Mean open→submit (s) | **63.62** | **26.07** |
| Median (s) | 59.3 | 24.9 |
| SD (s) | 21.9 | 10.6 |
| P10 / P90 (s) | 42.3 / 87.4 | 16.2 / 37.7 |

- Speed improvement: `(63.62 − 26.07) / 63.62 × 100 =` **59.0%**.
- Paired win rate: experimental faster on **255 / 258** cards (**98.8%**); 0 ties.
- Mean paired time saved: **37.54 s** per card.
- **Paired inference (report these):** for per-card differences \(d_i = T_{c,i} - T_{e,i}\), \(n = 258\), \(\bar d = 37.54\) s, \(s_d = 21.65\) s, paired \(t = 27.85\), two-sided \(p \ll 0.001\) (normal approximation), **95% CI for mean savings [34.90, 40.19] s**. Primary narrative may still lead with descriptive means and win rate; the test confirms the paired latency reduction is not a sampling artifact.

Dashboard cross-check (`OverviewContext.txt`): Mean control 63.6 s; mean experimental 26.1 s; speed improvement 59.0%.

## Accuracy results

### Record-level vs field-level (do not conflate)

Record-level audit (OverviewContext; n = 258 validated experimental records):

| Metric | Value |
| --- | --- |
| Major corrections | **9** |
| Record error rate | **3.5%** |
| System accuracy (1 − error rate) | **96.5%** |

Field-level marks (a record can contribute to several fields; marks are **not** a second count of major record failures):

| Field | Marked wrong | Share of audited |
| --- | --- | --- |
| Client name | 8 | 3.1% |
| Phone number | 8 | 3.1% |
| Date | 6 | 2.3% |
| Date promised | 70 | 27.1% |
| Instructions | 10 | 3.9% |
| Price | 23 | 8.9% |
| **Sum of field marks** | **125** | — |

Interpretation to include in the manuscript: many single-field mistakes were corrected inline during HITL review and were **not** escalated as the nine “major correction” record failures. Field-mark totals therefore exceed major record errors by design.

Date-promised nuance (novel relative formats such as “10 days”, “week-ish”):

| Slice | Wrong | Note |
| --- | --- | --- |
| All date-promised wrong | 70 (27.1%) | Dominated by novel relative wording |
| Of those, novel format | 69 (98.6%) | Expected schema mismatch, not OCR glyph failure |
| Wrong excl. novel | **1 (0.4%)** | Calendar-date failures nearly nil |

- Field accuracy excl. novel date-promised: **96.2%** (1423 / 1479).
- Field accuracy incl. novel: **91.9%** (1423 / 1548).
- Capstone materials also cite ≈96.5% raw extraction acceptability with ≈99.8% post-review acceptability under human validation—report both layers distinctly.

## Cost / ROI inputs and the 258 vs 248 gap

Token totals on experimental OCR calls with complete token instrumentation (**248 of 258** experimental rows):

| Input tokens | Output tokens | Measured API spend | N logged |
| --- | --- | --- | --- |
| 557,267 | 28,850 | **$0.0205** at $0.03 / M input and $0.13 / M output | **248** |

- **Gap explanation (required in manuscript):** ten experimental corpus labels lack `input_tokens` / `output_tokens` in the export (`R49`, `R50`, `R97`, `R116`, `R125`, `R158`, `R211`, `R228`, `R234`, `R258`). Timing and accuracy audits still cover all 258 pairs; unit-cost estimates use the 248 instrumented calls and are then scaled. Do not silently equate N = 248 with N = 258.
- Implied ≈ **$0.000083 per logged call** ($0.0205 / 248), or ≈ **$0.000079** when the study mix is expressed per audited experimental record using the OverviewContext convention—state which denominator you use and stay consistent.

Scaled projection formulas (protocol §4), using measured means and E = 0.035, wage Y = $25/hr (client-illustrative), X = 50,000:

| Quantity | Value |
| --- | --- |
| Baseline manual hours | X × 63.62 / 3600 ≈ **883.6 h** (~$22,090) |
| Expected HITL hours | X × [(E×63.62)+((1−E)×26.07)] / 3600 ≈ **380.3 h** (~$9,508) |
| Hours saved | ≈ **503.3 h** |
| Gross labor savings | ≈ **$12,580** |
| API cost at ~$0.000079/record | ≈ **$4** |
| Net savings (illustrative) | ≈ **$12,580** after API |

**Extrapolation caveats (required):** the 50k model applies the same mean times, major-error rate, and wage with no fatigue, learning, or quality drift; non-major field corrections are assumed not to add rework beyond the measured mean \(T_e = 26.07\) s. Present as a transparent planning scenario, not a forecast.

Use display math with `\mathrm{HITL}` / `\mathrm{base}` / `\mathrm{API}` subscripts, e.g.
\[
H_{\mathrm{HITL}} = \frac{X \cdot [E \cdot T_c + (1-E)\cdot T_e]}{3600}.
\]

## Efficacy verdict (for Discussion)

On this paired mobile-device study with typing-speed design controls, InkParse delivers a large, consistent latency reduction (~59%; paired 95% CI for mean savings ≈ 35–40 s) at high record-level acceptability (~96.5%), with remaining field error concentrated in relative “date promised” language rather than core identity/contact fields. Unit AI cost is negligible versus labor, so efficacy is dominated by human review time and schema handling of novel dates—not model invoice cost.
