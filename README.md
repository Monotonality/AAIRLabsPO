# ActriantQuickReports

A Python port of the [PaperOrchestra](https://github.com/google-research/paper-orchestra)
multi-agent pipeline. It turns unstructured raw materials (an idea plus an
experimental/observations log) into a polished LaTeX report, optionally compiled
to PDF.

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

# Full run against the bundled generic template
python -m quickreports --raw-materials-dir examples/demo_report

# Use your own template, enable plotting, write to a specific folder
python -m quickreports \
  --raw-materials-dir path/to/materials \
  --template-dir path/to/template \
  --use-plotting \
  --client "Acme Corp" \
  --classification Confidential \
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

A branded Actriant template ships inside `quickreports/templates/generic` and is
used by default.

## Actriant branding

The default template is a branded shell with a cover page, wordmark and mark,
brand-orange accent rules, a running header, a confidentiality footer, and clean
`booktabs` tables. Brand assets live in `templates/generic/assets/`.

When `template.tex` contains `<<MARKER>>` tokens, the Section Writing agent
returns only the report body and the pipeline fills the shell, so branding cannot
be lost during generation. Supported markers: `<<TITLE>>`, `<<SUBTITLE>>`,
`<<SHORT_TITLE>>`, `<<PDF_TITLE>>`, `<<DATE>>`, `<<CLASSIFICATION>>`,
`<<CLIENT_ROW>>`, `<<ABSTRACT>>`, `<<BODY>>`, `<<BIBLIOGRAPHY>>`. Custom
templates without markers fall back to full-document mode.

Chart colours and matplotlib styling are centralised in
`quickreports/branding.py` (black/grey series with an Actriant-orange
highlight). Use `--client`, `--classification`, and `--report-date` to set the
cover metadata.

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
