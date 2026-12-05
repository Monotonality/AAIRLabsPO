# Future Additions

Status: **proposal only**. Nothing in this document is implemented yet.

This is a planning document for making ActriantQuickReports more credible for
external readers and more dependable for internal use. The current reports
already look academic; the next gains come from metadata, verification,
reproducibility, and distribution rather than additional visual branding.

## Current baseline

- Four academic formats: IMRaD, Literature Review, Case Study, Brief Report.
- Single-column `article`-class LaTeX shell with Times-style text, abstract,
  keywords, numbered sections, running header, and references.
- Manuscripts are attributed to `Actriant Research Lab` (Actriant LLC).
- No marketing cover page, logo wall, or brand-colour scheme in manuscripts.
- Current light/dark horizontal and stacked lab wordmarks live in
  `quickreports/templates/generic/assets/`.
- Five-stage pipeline: outline, literature, plotting, writing, refinement.
- 24 unit tests pass; dry runs work without credentials or LaTeX.
- This environment has no LaTeX toolchain or LLM credentials, so PDF generation
  is not currently exercised end to end.

## Guiding principles

1. **Academic credibility over decoration.** A clean manuscript with real
   metadata and verified claims is more professional than a branded cover.
2. **Provenance by default.** Every published manuscript should be traceable to
   inputs, models, prompts, template version, and code revision.
3. **External-safe defaults.** A report should be suitable for an external reader
   unless internal-only fields are explicitly enabled.
4. **Optional internal review features.** Line numbers, draft watermarks, and
   audit summaries should be opt-in, not embedded in camera-ready output.
5. **No silent failures.** Strict modes should fail on unresolved citations,
   missing figures, unsupported numbers, or compile errors.
6. **No new runtime dependencies without approval.** Prefer the standard library
   and existing dependencies; keep optional tooling in `.[dev]`.
7. **Generated artifacts stay out of git.** Reports, PDFs, logs, and build
   outputs remain under `outputs/` unless a maintainer explicitly decides
   otherwise.

---

## Priority 0: External credibility

### 1. Author and manuscript metadata

**What:** Add an optional `metadata.json` in the raw-materials directory.

**Why:** The current template hardcodes the lab and report type. External papers
need named authors, affiliations, corresponding author details, funding,
conflicts, data availability, and a license.

**Proposed shape:**

```json
{
  "title": "Optional title override",
  "authors": [
    {
      "name": "Ada Lovelace",
      "affiliation": "Actriant Research Lab",
      "email": "ada@example.com",
      "orcid": "0000-0000-0000-0000"
    }
  ],
  "corresponding_author": "Ada Lovelace",
  "keywords": ["multi-agent systems", "academic writing"],
  "acknowledgements": "Supported by ...",
  "funding": "Grant ...",
  "competing_interests": "None declared.",
  "data_availability": "Data are available at ...",
  "code_availability": "Code is available at ...",
  "ethics": "Not applicable.",
  "license": "CC BY 4.0",
  "version": "1.0",
  "doi": "10.0000/example"
}
```

**Affected files:**

- `quickreports/pipeline.py` for config and context.
- `quickreports/agents/outline.py` and `section_writing.py` for title/keyword use.
- `quickreports/templates/generic/template.tex` for optional blocks.
- `quickreports/cli.py` for `--metadata`.
- `tests/test_smoke.py` for rendering tests.

**Acceptance criteria:**

- Missing `metadata.json` keeps current lab-only attribution.
- Present metadata renders authors, affiliations, corresponding author, and
  optional statements.
- Empty optional fields do not leave blank headings.
- Values are LaTeX-escaped and PDF metadata is populated.

**Effort:** Medium.

### 2. Optional front and back matter

**What:** Add optional manuscript blocks for acknowledgements, author
contributions (CRediT), funding, competing interests, data availability, code
availability, ethics, appendices, supplementary material, and AI-use disclosure.

**Why:** These are standard expectations for external publication and reviewer
trust. They should not appear when empty.

**Proposed markers:**

```text
<<ACKNOWLEDGEMENTS_BLOCK>>
<<AUTHOR_CONTRIBUTIONS_BLOCK>>
<<FUNDING_BLOCK>>
<<COMPETING_INTERESTS_BLOCK>>
<<DATA_AVAILABILITY_BLOCK>>
<<CODE_AVAILABILITY_BLOCK>>
<<ETHICS_BLOCK>>
<<AI_DISCLOSURE_BLOCK>>
<<APPENDIX_BLOCK>>
<<SUPPLEMENTARY_BLOCK>>
```

**Affected files:** template, section-writing agent, metadata loader, tests.

**Acceptance criteria:**

- Blocks appear only when populated.
- Blocks are placed consistently before references or after the main body.
- Internal reports can suppress selected blocks.

**Effort:** Medium.

### 3. Citation style control and citation audit

**What:** Support a configurable bibliography style, for example
`plain`, `unsrt`, `apalike`, or a `natbib` author-year mode. Produce a citation
audit.

**Why:** External venues require different reference styles. A citation that
exists but is never used, or a key used but missing from the map, is a visible
credibility problem.

**Proposed checks:**

- Every body citation key exists in `citation_map.json`.
- Every citation-map entry is used in the body, or is explicitly marked as
  background reading.
- Each entry has authors, title, year, venue, and DOI/URL when available.
- Duplicate titles and keys are reported.
- Optional DOI-resolution check via Crossref/OpenAlex.

**Affected files:**

- `quickreports/agents/literature.py`
- `quickreports/utils/scholar.py`
- `quickreports/templates/generic/template.tex`
- new `quickreports/audit.py` or equivalent validator module
- `quickreports/cli.py`

**Acceptance criteria:**

- `--citation-style` changes the rendered bibliography style.
- `citation_audit.json` reports missing, unused, incomplete, and duplicate
  references.
- `--strict` fails when body citations are unresolved.

**Effort:** Medium.

### 4. Preflight manuscript audit

**What:** Add a validation pass after drafting and before refinement/publication.

**Why:** This is the most effective way to prevent impressive-looking but
unreliable reports.

**Proposed checks:**

- All required format sections are present and in order.
- No unresolved `<<MARKER>>` tokens remain.
- Citation keys in the body are valid.
- Figure references point to prepared figures.
- Every figure/table is referenced at least once.
- Numeric claims in the body appear in the experimental log.
- Duplicate labels and missing captions are reported.
- Word count and estimated page count are reported.
- The document has matching `\begin`/`\end` environments for common cases.

**Proposed output:** `manuscript_audit.json` with `errors`, `warnings`, and
`info`, plus a human-readable summary in the run log.

**Affected files:**

- new validator module, for example `quickreports/audit.py`
- `quickreports/pipeline.py`
- `quickreports/cli.py`
- `tests/test_smoke.py`

**Acceptance criteria:**

- Audit runs offline and does not require an LLM.
- Default mode warns; `--strict` fails.
- The audit report is written into the run output directory.

**Effort:** Medium.

### 5. LaTeX diagnostics and compile policy

**What:** Improve `compile_latex` failure handling.

**Why:** Current failures print only a short tail. Internal users need to know
which error to fix; external releases should not be marked complete when
compilation fails.

**Proposed additions:**

- Parse the `.log` for the first real error and source line.
- Keep `.log`, `.blg`, and `.fls` files with `--keep-logs`.
- Add `--strict` to fail when compilation fails.
- Report missing packages and missing figure files clearly.
- Run `latexmk` twice when cross-references or bibliography need it.

**Affected files:** `quickreports/utils/latex.py`, pipeline, CLI, tests.

**Acceptance criteria:**

- A deliberately broken `.tex` reports the first actionable error.
- `--strict` exits non-zero on compile failure.
- Successful runs still return the PDF path.

**Effort:** Small to medium.

### 6. Provenance manifest

**What:** Expand run metadata into a manifest that supports audits and reruns.

**Proposed fields:**

- Package version and git commit.
- Template hash, guidelines hash, and input-file hashes.
- Model names, temperatures, and prompt versions.
- Literature query set and Semantic Scholar timestamps.
- Token usage and estimated cost when providers expose it.
- Stage timings, warning count, and audit result.
- LaTeX compiler and version when available.
- Output file hashes.

**Why:** Internal reviewers can reproduce a run; external readers can see how a
report was produced.

**Affected files:** `quickreports/pipeline.py`, `quickreports/llm/client.py`,
`quickreports/utils/latex.py`, tests.

**Acceptance criteria:**

- `run_manifest.json` is written for every non-dry run.
- No API keys or secrets are included.
- The manifest is stable enough to diff between runs.

**Effort:** Medium.

---

## Priority 1: Internal review and daily usability

### 7. Internal and external profiles

**What:** Add `--profile internal` and `--profile external`.

**Internal profile:**

- Line numbers for review.
- Optional draft watermark.
- Optional internal classification banner.
- Provenance appendix or audit summary.
- Review checklist artifact.

**External profile:**

- Clean camera-ready layout.
- Named authors and affiliations.
- Funding, conflicts, data/code availability.
- Citation style and license/DOI blocks.
- No internal notes or draft markers.

**Why:** One template should not pretend to serve both review and publication
without explicit mode selection.

**Affected files:** template, CLI, pipeline, metadata loader, tests.

**Acceptance criteria:**

- Internal and external outputs differ only by documented fields.
- External mode never includes internal-only notes.
- Existing default behavior remains academic and lab-attributed.

**Effort:** Medium.

### 8. CLI helpers

**What:** Add focused commands or flags:

- `quickreports doctor` - check credentials, LaTeX, Semantic Scholar, fonts, and
  output permissions.
- `quickreports init <dir>` - scaffold `idea.md`, `experimental_log.md`,
  `metadata.json`, `plots.json`, and `figures/`.
- `quickreports preview` - render the shell without an LLM for design review.
- `quickreports formats` - list formats and required sections.
- `quickreports open <output>` - open the final PDF or preview.

**Why:** These reduce onboarding friction and prevent avoidable failed runs.

**Affected files:** `quickreports/cli.py`, new helper modules, README, tests.

**Acceptance criteria:**

- Commands work without credentials where applicable.
- `doctor` gives actionable messages.
- `init` never overwrites existing files without confirmation.

**Effort:** Medium.

### 9. Caching and resumable runs

**What:** Cache Semantic Scholar and LLM responses; add stage checkpoints.

**Why:** Literature searches are rate-limited, model calls are expensive, and
internal users often need to rerun only refinement or compilation.

**Proposed additions:**

- `--cache-dir` with content-addressed request/response files.
- `--resume <run-dir>` to reuse outline, literature, figures, and draft stages.
- `--refresh-literature` to bypass cache intentionally.
- Clear cache policy documentation.

**Affected files:** `quickreports/llm/client.py`, `literature.py`, pipeline, CLI.

**Acceptance criteria:**

- Identical inputs can reuse cached results.
- Resume does not silently reuse stale inputs; hashes are checked.
- Cache files never contain secrets.

**Effort:** Medium to large.

### 10. Figure and table quality checks

**What:** Improve chart and table output for print and external review.

**Proposed additions:**

- Prefer vector PDF output for charts by default; allow PNG for previews.
- Use 300 dpi for raster output.
- Check that each figure/table has a label and caption.
- Check that every figure/table is referenced.
- Check units and decimal precision against the experimental log.
- Add support for table notes and source lines.
- Keep charts grayscale and colour-blind safe.

**Affected files:** `quickreports/agents/plotting.py`,
`quickreports/branding.py`, template, audit module, tests.

**Acceptance criteria:**

- Default chart output is print-ready.
- Audit reports missing captions/labels/references.
- Existing `plots.json` specs remain compatible.

**Effort:** Small to medium.

### 11. Review and release checklists

**What:** Add `docs/REVIEW_CHECKLIST.md` and `docs/RELEASE_CHECKLIST.md`.

**Internal review checklist:**

- Inputs are current and approved.
- Citations verified.
- Numbers match the experimental log.
- Figures render correctly.
- Audit warnings resolved or accepted.
- Classification and distribution list confirmed.

**External release checklist:**

- Authors and affiliations approved.
- Funding/conflicts/data/code statements present.
- Citation style matches venue.
- License and DOI assigned.
- PDF metadata and fonts correct.
- Anonymization removed only when appropriate.
- Final PDF and source archived.

**Why:** This is low-effort process documentation with high professional value.

**Affected files:** new `docs/` directory.

**Effort:** Small.

---

## Priority 2: Distribution and collaboration

### 12. License and community files

**What:** Add `LICENSE`, `CITATION.cff`, `CHANGELOG.md`, `CONTRIBUTING.md`,
`SECURITY.md`, and `CODE_OF_CONDUCT.md`.

**Why:** External collaborators and users need clear usage rights, citation
instructions, contribution rules, and security reporting.

**Decision required:** proprietary/all-rights-reserved versus an open-source
license such as MIT or Apache-2.0.

**Effort:** Small, but requires a maintainer decision.

### 13. Continuous integration

**What:** Add GitHub Actions for:

- Windows and Linux.
- Python 3.11, 3.12, and 3.13.
- Unit tests, `compileall`, dry run, and `python -m build`.
- `ruff` formatting/linting and `mypy` type checking.
- A LaTeX smoke compile in a TeX Live container or runner.
- Artifact upload for the demo PDF or preview images.

**Why:** A package intended for external use should prove it installs and runs
outside one developer machine.

**Effort:** Medium.

### 14. Packaging polish

**What:** Complete `pyproject.toml` metadata: authors, license, project URLs,
classifiers, keywords, and a single-source version. Add `py.typed` if type
information is intended to be public. Verify `python -m build` and install from
the wheel.

**Why:** This is required for PyPI or a private package index and prevents
surprises for downstream users.

**Effort:** Small to medium.

### 15. Documentation set

**What:** Add a `docs/` folder covering:

- Quickstart and installation.
- Format contracts.
- Raw-materials and `metadata.json` schemas.
- Template authoring and markers.
- Citation and audit workflow.
- Internal review and external release checklists.
- Troubleshooting and provider configuration.

**Why:** Current README is a good overview but not enough for external adoption.

**Effort:** Medium.

### 16. Venue templates

**What:** Add optional template directories for arXiv, IEEE, ACM, and Springer
styles.

**Why:** External users often need venue-specific layout and bibliography rules.

**Caveats:** These templates age, have license constraints, and require LaTeX
package availability. Keep them separate from the default academic shell.

**Effort:** Medium to large.

### 17. Accessibility and archival output

**What:** Investigate PDF/A, tagged PDF, embedded fonts, document language,
figure alt text, and accessible table markup.

**Why:** Some external venues and institutional archives require accessible or
archival PDFs.

**Caveats:** LaTeX accessibility support is uneven. Treat this as a later
specialized track rather than a default requirement.

**Effort:** Large.

### 18. Collaboration and approval workflow

**What:** Add optional internal workflow artifacts:

- Approval record with reviewer names and dates.
- Distribution list and classification metadata.
- Change summary between revisions.
- Comment-resolution checklist.

**Why:** Internal reports often need sign-off before external release.

**Caveats:** Avoid building a full review platform. Plain JSON/Markdown artifacts
are enough unless a real workflow need appears.

**Effort:** Medium.

---

## Suggested roadmap

### Phase 1: External credibility

1. Author/manuscript metadata.
2. Optional front/back matter.
3. Citation style and citation audit.
4. Preflight manuscript audit.
5. Release checklist.

### Phase 2: Internal trust

6. LaTeX diagnostics and strict compile policy.
7. Provenance manifest.
8. Figure/table QA.
9. Review checklist.

### Phase 3: Modes and usability

10. Internal/external profiles.
11. `doctor`, `init`, `preview`, and `formats` helpers.
12. Caching and resumable runs.

### Phase 4: Distribution

13. License and community files.
14. CI.
15. Packaging polish.
16. Documentation set.

### Phase 5: Later refinements

17. DOI/retraction checks.
18. Venue templates.
19. PDF/A and accessibility.
20. Collaboration/approval artifacts.

---

## Decisions needed

- Is the primary target internal reproducibility, external publication, or both?
- Should the project be proprietary/all-rights-reserved or open source?
- Should external mode support named authors, ORCID, and DOI now, or keep
  lab-only attribution for the next release?
- Do internal reports need classification banners and approval records?
- Are venue-specific templates required, or is the default academic shell enough?
- Should generated example PDFs be committed for documentation, or remain
  gitignored?

## Non-goals and things to avoid

- Do not add decorative covers, logo walls, or brand colours to academic
  manuscripts. Branding remains attribution to Actriant Research Lab.
- Do not treat unverified citations as acceptable.
- Do not add runtime dependencies without explicit approval.
- Do not commit generated reports, PDFs, or LaTeX build artifacts.
- Do not let `--strict` external builds pass with unresolved audit errors.
- Do not store API keys or raw secrets in provenance, caches, or logs.

## Definition of done for a future release

A future release can be considered externally credible when:

- A manuscript can be generated with author metadata and optional academic
  statements.
- The audit has no unresolved errors in strict mode.
- The PDF compiles in CI and its provenance is recorded.
- Citation style is configurable and audited.
- Internal review and external release outputs are clearly separated.
- Installation, licensing, and citation instructions are documented.
