# AGENTS.md - ActriantQuickReports

Python package that ports the PaperOrchestra multi-agent report pipeline.

## Commands

- Install: `pip install -e ".[dev]"`
- Test: `python -m unittest discover -s tests -v`
- Lint (optional): `python -m compileall quickreports`
- Dry run: `python -m quickreports --raw-materials-dir examples/demo_report --dry-run`

## Rules

- No new runtime dependencies without proposing them first.
- Keep imports of optional providers (google-genai, openai, matplotlib, requests) lazy so `--help` and dry runs work without credentials.
- Literature search uses OpenAlex (open data, no key) unless `SEMANTIC_SCHOLAR_API_KEY` is set; optional curated `sources.json` in raw materials is merged first.
- Never write API keys to files or logs. Use `.env` (gitignored) and `.env.example` for names only.
- Generated artifacts go under `outputs/` (gitignored). Do not commit generated reports or PDFs.
- Match the pipeline stages in `quickreports/pipeline.py`; extend agents rather than adding parallel flows.
- Reports are academic manuscripts in one of the formats defined in `quickreports/formats.py`; keep the default shell's single-column LaTeX style and the `Actriant Research Lab` attribution. Branding is attribution and typography, not an orange colour scheme.
- The default template depends on `<<MARKER>>` tokens; chart styling lives in `quickreports/branding.py` (grayscale).
- Title-page people use stacked name/title/email cells via `<<AUTHOR_BLOCK>>` from optional `metadata.json`; the lab byline sits beneath the author grid.
- Under the manuscript date, `<<RELEASE_BLOCK>>` shows `Released {date} · ID {ACTRL short id} · {Public|Internal|Client-Confidential}` from `metadata.json` `release` (defaults to report date / `released`). The short ID is wrapped in `\mbox{ID \texttt{...}}` so it does not line-break or visually split, and access letters like `I` stay distinct from digits.
- Deliverable IDs follow `ACTRL-{type}{subtype}{access}-{YYMM}-{SEQ}_{Slug}` (`quickreports/naming.py`); default outputs land under `outputs/<id>/` with matching `.pdf` / `.tex` copies.
- Current wordmarks are the light/dark SVGs in `quickreports/templates/generic/assets/`; do not reintroduce the retired wordmark files or the staging folder.
- After changes, run the unit tests and a dry run.
