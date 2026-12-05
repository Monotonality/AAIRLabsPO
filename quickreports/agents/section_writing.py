from __future__ import annotations

import json
import logging
import re
from datetime import datetime
from pathlib import Path
from typing import Any

from quickreports.agents.base import BaseAgent
from quickreports.authors import Author, pdf_author_string, render_author_block
from quickreports.formats import ReportFormat
from quickreports.llm.client import LLMClient, LLMError, extract_json
from quickreports.naming import ReportId, render_release_block
from quickreports.utils.files import read_json, read_text, write_text
from quickreports.utils.text import escape_latex, strip_code_fences

SHELL_MARKER = "<<BODY>>"

SHELL_SYSTEM_TEMPLATE = """You write the body of a professional academic paper for
Actriant Research Lab.

Target format: {label}
Required top-level sections, in order: {sections}
Format guidance: {guidance}

Return the manuscript parts using exactly these delimiters (no JSON, no fences):
<<<TITLE>>>
concise academic title in plain text
<<<SUBTITLE>>>
optional one-line subtitle; leave blank if unnecessary
<<<ABSTRACT>>>
150-220 word abstract as LaTeX text
<<<KEYWORDS>>>
keyword one; keyword two; keyword three
<<<BODY>>>
LaTeX sections only
<<<END>>>

Rules for the body block:
- Start with \\section{{{first_section}}} and keep the required section order.
- Do NOT include a preamble, \\documentclass, \\begin{{document}}, title block,
  abstract, keywords, table of contents, or bibliography; the academic shell
  provides those.
- Use exactly the required top-level sections. Do not add a separate conclusion
  for the Brief Report format.
- Use figures and citation keys exactly as supplied. Never invent either.
- Use every numeric result exactly as written in the experimental log.
- Prefer \\booktabs tables, short captions, and formal academic prose.
- Cite related work where useful, but never invent a citation key.
- Cross-references must resolve: use \\ref only with a matching \\label; prefer
  Table~/\\ref{{...}} or Figure~/\\ref{{...}} over Section~/\\ref{{...}} when
  pointing at a table or figure.
- In math mode use \\mathrm{{HITL}} (or similar) for multi-letter subscripts;
  never \\text{{hitl}}. Keep each equation self-contained in one
  equation environment; do not leave a bare assignment fragment in the prose
  immediately above the display.
- When the experimental log explains data gaps, metric definitions, statistical
  tests, or extrapolation caveats, include those clarifications in Methods /
  Analysis / Lessons Learned as appropriate.
"""

FULL_SYSTEM_TEMPLATE = """You are the Section Writing Agent in a multi-agent
academic report pipeline. You write a complete, self-contained LaTeX document
from a plan, raw materials, verified citations, and prepared figures.

Target format: {label}
Required top-level sections, in order: {sections}
Format guidance: {guidance}

Hard rules:
- Output LaTeX only. No markdown fences, no commentary before or after.
- The document must start with \\documentclass and end with \\end{{document}}.
- Preserve the template's academic layout and the Actriant Research Lab
  attribution exactly. Do not add a marketing cover page or a colour scheme.
- Use exactly the required top-level sections, in order.
- Cite only keys present in the supplied citation map. Never invent citations.
- Use every numeric result exactly as written in the experimental log.
- Reference figures that exist in the supplied figure list; use their labels.
- Follow the report guidelines for structure, length, and tone.
- Cross-references must resolve (matching \\label for every \\ref). Prefer
  Table~/Figure~ references over Section~ when the target is a float.
- Multi-letter math subscripts use \\mathrm{{...}} (e.g. H_{{\\mathrm{{HITL}}}}).
- Surface methodology clarifications from the experimental log (sample gaps,
  record vs field errors, significance tests, scaling assumptions).
"""


class SectionWritingAgent(BaseAgent):
    name = "section_writing"

    def __init__(self, llm: LLMClient, logger: logging.Logger | None = None):
        super().__init__(llm, logger)

    def run(
        self,
        *,
        outline: dict[str, Any],
        idea_path: Path,
        experimental_log_path: Path,
        template_path: Path,
        guidelines_path: Path,
        citation_map_path: Path,
        figures_info_path: Path,
        output_path: Path,
        model: str,
        report_format: ReportFormat,
        report_date: str | None = None,
        authors: list[Author] | None = None,
        report_id: ReportId | None = None,
        release_date: str | None = None,
        release_status: str | None = None,
    ) -> Path:
        citations = read_json(citation_map_path, default={}) or {}
        figures = read_json(figures_info_path, default=[]) or []
        template_text = read_text(template_path)
        idea_text = read_text(idea_path)
        experimental_log_text = read_text(experimental_log_path)
        guidelines_text = read_text(guidelines_path)

        if SHELL_MARKER in template_text:
            latex = self._write_branded(
                template_text=template_text,
                outline=outline,
                idea_text=idea_text,
                experimental_log_text=experimental_log_text,
                guidelines_text=guidelines_text,
                citations=citations,
                figures=figures,
                model=model,
                report_format=report_format,
                report_date=report_date,
                authors=authors or [],
                report_id=report_id,
                release_date=release_date,
                release_status=release_status,
            )
        else:
            latex = self._write_full(
                template_text=template_text,
                outline=outline,
                idea_text=idea_text,
                experimental_log_text=experimental_log_text,
                guidelines_text=guidelines_text,
                citations=citations,
                figures=figures,
                model=model,
                report_format=report_format,
            )

        write_text(output_path, latex)
        self.log("Draft written to %s", output_path)
        return output_path

    def _write_branded(
        self,
        *,
        template_text: str,
        outline: dict[str, Any],
        idea_text: str,
        experimental_log_text: str,
        guidelines_text: str,
        citations: dict[str, Any],
        figures: list[Any],
        model: str,
        report_format: ReportFormat,
        report_date: str | None,
        authors: list[Author],
        report_id: ReportId | None = None,
        release_date: str | None = None,
        release_status: str | None = None,
    ) -> str:
        self.log("Drafting the %s manuscript for the academic shell", report_format.label)
        system_instruction = SHELL_SYSTEM_TEMPLATE.format(
            label=report_format.label,
            sections=report_format.section_list,
            guidance=report_format.guidance,
            first_section=report_format.sections[0],
        )
        prompt = f"""# Target Format
{report_format.label}: {report_format.section_list}

# Outline
{json.dumps(outline, indent=2, ensure_ascii=False)}

# Idea / Brief
{idea_text}

# Experimental Log / Observations
{experimental_log_text}

# Report Guidelines
{guidelines_text}

# Verified Citation Keys
{_citation_lines(citations)}

# Available Figures
{_figure_lines(figures)}

Write the delimited manuscript parts now."""

        text = self.llm.generate(
            prompt,
            model=model,
            system_instruction=system_instruction,
            temperature=0.4,
        )
        data = _parse_shell_response(text, outline=outline)
        title = str(data.get("title") or outline.get("title") or "Actriant Report").strip()
        subtitle = str(data.get("subtitle") or "").strip()
        abstract = _clean_block(str(data.get("abstract") or ""))
        body = _extract_body(_clean_block(str(data.get("body") or "")))
        if not body:
            raise ValueError("Section writing agent returned an empty body")
        _warn_missing_sections(self, body, report_format)

        keywords = _keyword_text(data.get("keywords"))
        date_text = report_date or _format_date()
        author_block = render_author_block(authors)
        release_block = render_release_block(
            report_id,
            release_date=release_date,
            report_date=date_text,
            status=release_status,
        )
        values = {
            "<<TITLE>>": escape_latex(title),
            "<<SUBTITLE_BLOCK>>": (
                f"\\vspace{{0.75em}}\n"
                f"{{\\large\\itshape {escape_latex(subtitle)}\\par}}\n"
                f"\\vspace{{0.75em}}\n"
                if subtitle
                else ""
            ),
            "<<SHORT_TITLE>>": escape_latex(_short_title(title)),
            "<<PDF_TITLE>>": _pdf_text(title),
            "<<PDF_AUTHOR>>": _pdf_text(pdf_author_string(authors)),
            "<<AUTHOR_BLOCK>>": author_block,
            "<<DATE>>": escape_latex(date_text),
            "<<RELEASE_BLOCK>>": release_block,
            "<<ABSTRACT>>": abstract,
            "<<KEYWORDS>>": keywords,
            "<<BODY>>": body,
            "<<BIBLIOGRAPHY>>": _bibliography_block(citations),
        }
        # Templates without the newer markers stay compatible.
        if "<<AUTHOR_BLOCK>>" not in template_text:
            values.pop("<<AUTHOR_BLOCK>>", None)
        if "<<PDF_AUTHOR>>" not in template_text:
            values.pop("<<PDF_AUTHOR>>", None)
        if "<<RELEASE_BLOCK>>" not in template_text:
            values.pop("<<RELEASE_BLOCK>>", None)
        return fill_template(template_text, values)

    def _write_full(
        self,
        *,
        template_text: str,
        outline: dict[str, Any],
        idea_text: str,
        experimental_log_text: str,
        guidelines_text: str,
        citations: dict[str, Any],
        figures: list[Any],
        model: str,
        report_format: ReportFormat,
    ) -> str:
        self.log("Drafting the full %s manuscript from the custom template", report_format.label)
        system_instruction = FULL_SYSTEM_TEMPLATE.format(
            label=report_format.label,
            sections=report_format.section_list,
            guidance=report_format.guidance,
        )
        prompt = f"""# Target Format
{report_format.label}: {report_format.section_list}

# Outline
{json.dumps(outline, indent=2, ensure_ascii=False)}

# Idea / Brief
{idea_text}

# Experimental Log / Observations
{experimental_log_text}

# LaTeX Template
{template_text}

# Report Guidelines
{guidelines_text}

# Verified Citation Keys
{_citation_lines(citations)}

# Available Figures
{_figure_lines(figures)}

Write the full LaTeX document now."""

        text = self.llm.generate(
            prompt,
            model=model,
            system_instruction=system_instruction,
            temperature=0.5,
        )
        return strip_code_fences(text) + "\n"


def fill_template(template_text: str, values: dict[str, str]) -> str:
    """Replace ``<<MARKER>>`` tokens in a branded shell."""

    result = template_text
    for marker, value in values.items():
        result = result.replace(marker, value)
    unresolved = re.findall(r"<<[A-Z_]+>>", result)
    if unresolved:
        raise ValueError(f"Unresolved template markers: {sorted(set(unresolved))}")
    return result


def _parse_shell_response(text: str, *, outline: dict[str, Any]) -> dict[str, Any]:
    """Parse delimited shell output, falling back to JSON if needed."""

    delimited = _parse_delimited_shell(text)
    if delimited.get("body"):
        return delimited

    try:
        data = extract_json(text)
    except LLMError as exc:
        raise ValueError(
            "Section writing agent returned neither delimited fields nor valid JSON"
        ) from exc
    if not isinstance(data, dict):
        raise ValueError("Section writing agent expected a JSON object")
    if not data.get("title"):
        data["title"] = outline.get("title") or "Actriant Report"
    return data


def _parse_delimited_shell(text: str) -> dict[str, Any]:
    cleaned = strip_code_fences(text).strip()
    pattern = re.compile(
        r"<<<TITLE>>>\s*(.*?)\s*"
        r"<<<SUBTITLE>>>\s*(.*?)\s*"
        r"<<<ABSTRACT>>>\s*(.*?)\s*"
        r"<<<KEYWORDS>>>\s*(.*?)\s*"
        r"<<<BODY>>>\s*(.*?)\s*"
        r"<<<END>>>",
        flags=re.DOTALL | re.IGNORECASE,
    )
    match = pattern.search(cleaned)
    if not match:
        # Tolerate a missing END marker when BODY is last.
        loose = re.compile(
            r"<<<TITLE>>>\s*(.*?)\s*"
            r"<<<SUBTITLE>>>\s*(.*?)\s*"
            r"<<<ABSTRACT>>>\s*(.*?)\s*"
            r"<<<KEYWORDS>>>\s*(.*?)\s*"
            r"<<<BODY>>>\s*(.*)",
            flags=re.DOTALL | re.IGNORECASE,
        )
        match = loose.search(cleaned)
    if not match:
        return {}
    title, subtitle, abstract, keywords, body = match.groups()
    return {
        "title": title.strip(),
        "subtitle": subtitle.strip(),
        "abstract": abstract.strip(),
        "keywords": [
            part.strip()
            for part in re.split(r"[;\n]", keywords)
            if part.strip()
        ]
        or keywords.strip(),
        "body": body.strip(),
    }


def _citation_lines(citations: dict[str, Any]) -> str:
    lines = [
        f"- {entry.get('key')}: {entry.get('title')}"
        for entry in citations.values()
        if isinstance(entry, dict) and entry.get("key")
    ]
    return "\n".join(lines) if lines else "(none available; avoid citations)"


def _figure_lines(figures: list[Any]) -> str:
    lines = [
        f"- figures/{figure.get('file')} | caption: {figure.get('caption')} "
        f"| label: {figure.get('label')}"
        for figure in figures
        if isinstance(figure, dict) and figure.get("file")
    ]
    return "\n".join(lines) if lines else "(none available; do not reference figures)"


def _bibliography_block(citations: dict[str, Any]) -> str:
    if not citations:
        return "% No verified citations were available for this report."
    return "\\bibliographystyle{plainnat}\n\\bibliography{references}"


def _clean_block(text: str) -> str:
    return strip_code_fences(text).strip()


def _keyword_text(value: Any) -> str:
    if isinstance(value, str):
        items = re.split(r"[,;]", value)
    elif isinstance(value, list):
        items = value
    else:
        items = []
    cleaned = [escape_latex(str(item).strip()) for item in items if str(item).strip()]
    return ", ".join(cleaned) if cleaned else "Not specified."


def _warn_missing_sections(agent: BaseAgent, body: str, report_format: ReportFormat) -> None:
    missing = [
        section
        for section in report_format.sections
        if not re.search(
            r"\\section\*?\{\s*" + re.escape(section) + r"\s*\}",
            body,
            flags=re.IGNORECASE,
        )
    ]
    if missing:
        agent.warn("Draft is missing required sections: %s", ", ".join(missing))


def _extract_body(text: str) -> str:
    if "\\begin{document}" in text:
        text = text.split("\\begin{document}", 1)[1]
    if "\\end{document}" in text:
        text = text.split("\\end{document}", 1)[0]
    text = re.sub(r"\\maketitle|\\tableofcontents", "", text)
    text = re.sub(
        r"\\begin\{titlepage\}.*?\\end\{titlepage\}",
        "",
        text,
        flags=re.DOTALL,
    )
    text = re.sub(
        r"\\begin\{abstract\}.*?\\end\{abstract\}",
        "",
        text,
        flags=re.DOTALL,
    )
    text = re.sub(r"\\bibliographystyle\{[^}]*\}", "", text)
    text = re.sub(r"\\bibliography\{[^}]*\}", "", text)
    return text.strip()


def _short_title(title: str, limit: int = 52) -> str:
    """Running-header title truncated on a word boundary (never mid-word)."""

    cleaned = " ".join(title.split())
    if len(cleaned) <= limit:
        return cleaned
    cut = cleaned[: limit - 3].rstrip()
    if " " in cut:
        cut = cut.rsplit(" ", 1)[0]
    return cut.rstrip(" ,;:.-") + "..."


def _pdf_text(text: str) -> str:
    return re.sub(r"[\\{}%&$#_^~]", " ", text).strip()


def _format_date() -> str:
    now = datetime.now()
    return f"{now.day} {now.strftime('%B %Y')}"
