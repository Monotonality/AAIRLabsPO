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
- Never write API keys to files or logs. Use `.env` (gitignored) and `.env.example` for names only.
- Generated artifacts go under `outputs/` (gitignored). Do not commit generated reports or PDFs.
- Match the pipeline stages in `quickreports/pipeline.py`; extend agents rather than adding parallel flows.
- Preserve Actriant branding. The default template depends on `<<MARKER>>` tokens and `assets/` logos; see `BRAND_PROTOCOL.md` in the Actriant repo. Chart colours live in `quickreports/branding.py`.
- After changes, run the unit tests and a dry run.
