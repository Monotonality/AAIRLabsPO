from __future__ import annotations

import json
import logging
import re
from datetime import datetime
from pathlib import Path
from typing import Any

from quickreports.agents.base import BaseAgent
from quickreports.llm.client import LLMClient
from quickreports.utils.files import read_json, read_text, write_text
from quickreports.utils.text import escape_latex, strip_code_fences

SHELL_MARKER = "<<BODY>>"

SHELL_SYSTEM = """You write the body of a professional Actriant report.

Return JSON only, with exactly these keys:
{
  "title": "concise report title in plain text",
  "subtitle": "one-line subtitle in plain text",
  "abstract": "150-220 word executive summary as LaTeX text",
  "body": "LaTeX sections only"
}

Rules for "body":
- Start with \\section{Introduction} and use numbered sections.
- Do NOT include a preamble, \\documentclass, \\begin{document}, \\maketitle,
  cover page, table of contents, or bibliography; the branded shell provides
  those.
- Use figures and citation keys exactly as supplied. Never invent either.
- Use every numeric result exactly as written in the experimental log.
- Prefer \\booktabs tables, short captions, and clean prose.
- Output LaTeX only inside the JSON string. Escape backslashes as JSON requires.
"""

FULL_SYSTEM = """You are the Section Writing Agent in a multi-agent report
pipeline. You write a complete, self-contained LaTeX document from a plan, raw
materials, verified citations, and prepared figures.

Hard rules:
- Output LaTeX only. No markdown fences, no commentary before or after.
- The document must start with \\documentclass and end with \\end{document}.
- Preserve the template's preamble, cover page, headers, footers, colours, and
  logos exactly. Do not remove or restyle Actriant branding.
- Cite only keys present in the supplied citation map. Never invent citations.
- Use every numeric result exactly as written in the experimental log.
- Reference figures that exist in the supplied figure list; use their labels.
- Follow the report guidelines for structure, length, and tone.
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
        client: str = "",
        classification: str = "Confidential",
        report_date: str | None = None,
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
                client=client,
                classification=classification,
                report_date=report_date,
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
        client: str,
        classification: str,
        report_date: str | None,
    ) -> str:
        self.log("Drafting the report body for the branded shell")
        prompt = f"""# Outline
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

Write the report JSON now."""

        data = self.llm.generate_json(
            prompt,
            model=model,
            system_instruction=SHELL_SYSTEM,
            temperature=0.5,
        )
        if not isinstance(data, dict):
            raise ValueError("Section writing agent expected a JSON object")

        title = str(data.get("title") or outline.get("title") or "Actriant Report").strip()
        subtitle = str(data.get("subtitle") or "").strip()
        abstract = _clean_block(str(data.get("abstract") or ""))
        body = _extract_body(_clean_block(str(data.get("body") or "")))
        if not body:
            raise ValueError("Section writing agent returned an empty body")

        date_text = report_date or _format_date()
        values = {
            "<<TITLE>>": escape_latex(title),
            "<<SUBTITLE>>": escape_latex(subtitle),
            "<<SHORT_TITLE>>": escape_latex(_short_title(title)),
            "<<PDF_TITLE>>": _pdf_text(title),
            "<<DATE>>": escape_latex(date_text),
            "<<CLASSIFICATION>>": escape_latex(classification),
            "<<CLIENT_ROW>>": (
                f"\\textsf{{\\bfseries Prepared for}} & {escape_latex(client)} \\\\[3pt]\n"
                if client
                else ""
            ),
            "<<ABSTRACT>>": abstract,
            "<<BODY>>": body,
            "<<BIBLIOGRAPHY>>": _bibliography_block(citations),
        }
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
    ) -> str:
        self.log("Drafting the full manuscript from the custom template")
        prompt = f"""# Outline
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
            system_instruction=FULL_SYSTEM,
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
    return "\\bibliographystyle{plain}\n\\bibliography{references}"


def _clean_block(text: str) -> str:
    return strip_code_fences(text).strip()


def _extract_body(text: str) -> str:
    if "\\begin{document}" in text:
        text = text.split("\\begin{document}", 1)[1]
    if "\\end{document}" in text:
        text = text.split("\\end{document}", 1)[0]
    text = re.sub(r"\\maketitle|\\tableofcontents", "", text)
    text = re.sub(r"\\bibliographystyle\{[^}]*\}", "", text)
    text = re.sub(r"\\bibliography\{[^}]*\}", "", text)
    return text.strip()


def _short_title(title: str, limit: int = 62) -> str:
    if len(title) <= limit:
        return title
    return title[: limit - 3].rstrip() + "..."


def _pdf_text(text: str) -> str:
    return re.sub(r"[\\{}%&$#_^~]", " ", text).strip()


def _format_date() -> str:
    now = datetime.now()
    return f"{now.day} {now.strftime('%B %Y')}"
