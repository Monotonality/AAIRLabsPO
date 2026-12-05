# ActriantQuickReports

A Python port of the [PaperOrchestra](https://github.com/google-research/paper-orchestra)
multi-agent pipeline. It turns unstructured raw materials (an idea plus an
experimental/observations log) into a professional academic LaTeX manuscript,
optionally compiled to PDF.

Reports are written as one of four academic formats, selected with `--format`:

- `imrad` (default) - Introduction, Methods, Results, Discussion, Conclusion
- `literature-review` - Introduction, Review Methodology, Findings, Discussion,
  Conclusion
- `case-study` - Introduction, Background, Case Description, Analysis, Lessons
  Learned, Conclusion
- `brief-report` - Introduction, Methods, Results, Discussion

The pipeline mirrors PaperOrchestra's five stages:

1. **Outline** - turns materials into a structured JSON plan
2. **Literature** - discovers candidates, verifies them through Semantic Scholar,
   and produces a citation map plus `references.bib`
3. **Plotting** - copies supplied figures and renders simple charts from a
   `plots.json` spec
4. **Section writing** - drafts the full LaTeX manuscript
5. **Content refinement** - reviews and revises the draft over several rounds,
   then compiles a PDF when a LaTeX toolchain is available

## Install

```bash
python -m venv .venv
. .venv/Scripts/activate        # Windows PowerShell: .venv\Scripts\Activate.ps1
pip install -e ".[dev]"
```

Copy `.env.example` to `.env` and add the credentials for the provider you use:

- Gemini: `GEMINI_API_KEY`, or `VERTEX_AI_PROJECT` + `VERTEX_AI_LOCATION`
- OpenAI: `OPENAI_API_KEY` (used automatically for `gpt*` / `o*` model names)
- Optional: `SEMANTIC_SCHOLAR_API_KEY`

## Quick start

```bash
# Validate inputs and print the plan without calling an LLM
python -m quickreports --raw-materials-dir examples/demo_report --dry-run

# Full run against the bundled academic template
python -m quickreports --raw-materials-dir examples/demo_report

# Select a format, enable plotting, write to a specific folder
python -m quickreports \
  --raw-materials-dir path/to/materials \
  --template-dir path/to/template \
  --format case-study \
  --use-plotting \
  --output-dir outputs/my-report
```

The installed console script is equivalent:

```bash
quickreports --raw-materials-dir examples/demo_report --dry-run
```

## Raw materials layout

```
raw_materials/
  idea.md                 # required (override with --idea-filename)
  experimental_log.md     # required (override with --experimental-log-filename)
  figures/                # optional pre-made figures (pdf/png/jpg)
  plots.json              # optional chart specs rendered by the plotting agent
```

`plots.json` is a list of specs:

```json
[
  {"kind": "bar", "file": "accuracy.png", "title": "Accuracy",
   "x": ["A", "B"], "y": [0.81, 0.87], "xlabel": "Model", "ylabel": "Score"}
]
```

## Template layout

A template directory contains:

- `template.tex` - LaTeX shell (required)
- `guidelines.md` - formatting/content guidance (required)
- `references.bib` - seeded bibliography (optional)

An academic Actriant Research Lab template ships inside
`quickreports/templates/generic` and is used by default. The `assets/` folder
holds the standalone A-mark and the current horizontal and stacked wordmarks in
light and dark SVG variants (`WORDMARKS.md` documents their geometry and
colour). These are kept for non-report brand surfaces; the manuscript template
does not use logos or brand colours.

## Actriant attribution

The default template is a conventional single-column research paper: title
block, abstract, keywords, numbered sections, running header, and references.
It is attributed to **Actriant Research Lab** (Actriant LLC). Branding is
textual and typographic rather than a colour scheme; the manuscript deliberately
uses a Times-style serif face and grayscale figures.

When `template.tex` contains `<<MARKER>>` tokens, the Section Writing agent
returns only the report body and the pipeline fills the shell, so the academic
layout and attribution cannot be lost during generation. Supported markers:
`<<TITLE>>`, `<<SUBTITLE_BLOCK>>`, `<<SHORT_TITLE>>`, `<<PDF_TITLE>>`,
`<<PDF_AUTHOR>>`, `<<AUTHOR_BLOCK>>`, `<<DATE>>`, `<<RELEASE_BLOCK>>`,
`<<ABSTRACT>>`, `<<KEYWORDS>>`, `<<BODY>>`, `<<BIBLIOGRAPHY>>`. Custom templates
without markers fall back to full-document mode.

Chart styling is centralised in `quickreports/branding.py` as a print-friendly
grayscale series. Use `--format` and `--report-date` to select the structure and
override the manuscript date.

## Output layout

```
outputs/report-<timestamp>/
  raw_materials/                  # copy of inputs
  latex_writeup/                  # template + figures + raw_draft_paper.tex
  outline.json                    # stage 1
  literature_agent_output/        # stage 2 (citation_map.json, references.bib, candidates.json)
  content_refinement_workdir/     # stage 5 (final_paper.tex, refinement_history.json)
  final_paper.tex                 # copy of the refined source
  final_paper.pdf                 # when LaTeX is installed
  run_summary.json                # paths and stage metadata
```

## Differences from PaperOrchestra

- Reports use one of four academic formats (IMRaD, Literature Review, Case Study,
  or Brief Report) selected with `--format`.
- Literature discovery calls the Semantic Scholar search API directly instead
  of an LLM web-search tool; the LLM only proposes queries.
- Plotting renders declarative `plots.json` specs with matplotlib. PaperBanana
  (LLM-generated diagrams with a VLM critic) is not ported.
- Refinement uses a single review-and-revise loop rather than AgentReview's
  full rubric.
- The PaperWritingBench dataset and autorater suite are not included.

## Tests

```bash
python -m unittest discover -s tests -v
```

Tests use only the standard library and do not require credentials or a LaTeX
installation.
