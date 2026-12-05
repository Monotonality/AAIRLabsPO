# Research brief: InkParse digitization efficacy (Internal)

## Question

How effective is InkParse—a mobile-friendly, human-in-the-loop OCR system for handwritten jewelry intake cards—at reducing transcription time while preserving acceptable accuracy and economic ROI relative to fully manual entry?

## Setting

- Client context (Internal — name the site): Lapidary Arts Jewelry (Plano, TX), multi-decade paper archive of custom-order / repair intake cards.
- System: browser-based InkParse UI; multimodal extraction via OpenRouter (Qwen family flash models); Supabase persistence; human review before save.
- Schema (six fields): Client Name, Phone Number, Date, Date Promised, Instructions / Article Details, Price.

## Authorship (preserve on the title page)

- Sole author: Adam Torres (Actriant Research Lab).
- Access: Internal. Manuscript and release date: **13 November 2026**.

## Design constraints for the manuscript

- Frame as an Actriant Research Lab empirical evaluation / case study of solution efficacy (not a sales brochure).
- Primary evidence is the paired control vs experimental timing study on 258 audited corpus cards (study export `study-entries-20261205.csv`), plus the audited accuracy summary in `OverviewContext.txt` and the evaluation protocol.
- Both participants used **mobile devices** of the same device class; **typing speed was accounted for** in the study design (warm-up practice, same UI/card order, operator differences reported as a residual limitation). Do not invent unsupported covariate regressions.
- Emphasize efficacy: speed, accuracy (record-level vs field-level), and cost/ROI at archive scale.
- Keep claims tied to measured means: control ≈ 63.6 s, experimental ≈ 26.1 s, ≈ 59% speed improvement; record-level system accuracy ≈ 96.5% (9 major corrections / 258); field accuracy ≈ 96.2% excluding novel date-promised formats.
- **Mandatory clarifications (from the experimental log):**
  1. Explain the **258 audited pairs vs 248 token-logged API calls** gap (10 experimental rows lack token telemetry).
  2. Distinguish **9 major record-level corrections** from **125 field-level wrong marks** (field marks are not a second record-error rate).
  3. State that **69/70 date-promised** misses are novel relative wording vs ISO-8601 validation.
  4. Note **interrupted = false** on all 516 timed rows and treat it as a telemetry/limitation point.
  5. Report the **paired t-test / 95% CI** on per-card time savings from the log (do not invent other tests).
  6. Flag the **50,000-card extrapolation** as a simplified linear projection (no fatigue, no separate non-major rework time).
- LaTeX: use `H_{\mathrm{HITL}}`, `C_{\mathrm{API}}`, etc.; never leave unresolved `Section~\ref`; never emit bibliography placeholder notes.

## Desired contribution

A clear Internal efficacy verdict for lean jewelry operations teams considering HITL OCR for historical card backfills, with transparent formulas stakeholders can recompute from the raw logs.
