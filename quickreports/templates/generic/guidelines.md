# Actriant Research Lab Manuscript Guidelines

## Voice

- Academic and precise: state the question, method, evidence, and limits.
- Formal but readable: write for expert readers without unnecessary jargon.
- Evidence-led: distinguish observation, interpretation, and speculation.
- No marketing adjectives, exclamation marks, or calls to action.

## Format

The pipeline selects one of four academic structures and supplies the exact
section list to the outline and writing agents:

- **IMRaD** - Introduction, Methods, Results, Discussion, Conclusion.
- **Literature Review** - Introduction, Review Methodology, Findings, Discussion,
  Conclusion.
- **Case Study** - Introduction, Background, Case Description, Analysis, Lessons
  Learned, Conclusion.
- **Brief Report** - Introduction, Methods, Results, Discussion.

Use exactly the required top-level sections, in order. Add subsections only when
they improve comprehension. Do not add an executive summary, cover page, or
table of contents.

## Evidence

- Ground every quantitative claim in the supplied experimental log. Do not invent
  numbers, datasets, baselines, or citations.
- Cite only verified keys from the citation map.
- When figures are available, reference each one in the text and keep captions
  short and factual.
- State limitations in the Discussion (or Lessons Learned for case studies).

## Authorship

- Optional `metadata.json` authors are rendered as stacked name / title / email
  cells, with **Actriant Research Lab** beneath the author grid.
- If no authors are supplied, keep the lab-only byline.
- Under the manuscript date, the pipeline prints a release line when an ACTRL
  ID is available, e.g. `Released 5 December 2026 · ACTRL-12P-2612-01 · Public`.
  Set `release.date` / `release.status` in `metadata.json` (defaults to the
  report date and `released`). Access (`P` / `I` / `C`) appears on the same line.

## Attribution and typography

- The manuscript is attributed to **Actriant Research Lab** (Actriant LLC).
  Preserve that attribution; it is the branding.
- Use the conventional academic LaTeX shell: Times-style serif text,
  single-column layout, numbered sections, `booktabs` tables, and a references
  section.
- Do not add a marketing cover page, logo wall, brand-orange accents, gradients,
  decorative boxes, or shadows.
- Keep charts grayscale and readable in print.
- Keep the LaTeX compiling: close every environment and escape special
  characters.
