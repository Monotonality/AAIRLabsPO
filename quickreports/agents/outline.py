from __future__ import annotations

import logging
from pathlib import Path
from typing import Any

from quickreports.agents.base import BaseAgent
from quickreports.formats import ReportFormat
from quickreports.llm.client import LLMClient
from quickreports.utils.files import read_text, write_json

SYSTEM_TEMPLATE = """You are the Outline Agent in a multi-agent academic report
pipeline. You read raw pre-writing materials and produce a disciplined JSON plan
for the rest of the pipeline. Return JSON only, with no prose or markdown fences.

Target format: {label}
Required top-level sections, in order: {sections}
Format guidance: {guidance}

Required schema:
{{
  "title": "string",
  "abstract_bullets": ["string"],
  "visualization_plan": [
    {{"name": "string", "kind": "bar|line|diagram", "description": "string",
     "data_source": "string"}}
  ],
  "literature_strategy": {{
    "macro_context": "string",
    "queries": ["string"],
    "citation_hints": ["string"]
  }},
  "section_plan": [
    {{"heading": "string", "bullets": ["string"]}}
  ]
}}

Rules:
- Use exactly the required top-level sections, with the same names and order.
- Ground every plan item in the supplied materials.
- Write for an academic audience; avoid marketing language.
- Literature queries must be short, specific search strings (5-8 of them).
- Do not invent experimental numbers, citations, or results.
"""


class OutlineAgent(BaseAgent):
    name = "outline"

    def __init__(self, llm: LLMClient, logger: logging.Logger | None = None):
        super().__init__(llm, logger)

    def run(
        self,
        *,
        idea_path: Path,
        experimental_log_path: Path,
        template_path: Path,
        guidelines_path: Path,
        output_path: Path,
        model: str,
        report_format: ReportFormat,
    ) -> dict[str, Any]:
        self.log("Building %s outline", report_format.label)
        system_instruction = SYSTEM_TEMPLATE.format(
            label=report_format.label,
            sections=report_format.section_list,
            guidance=report_format.guidance,
        )
        prompt = f"""# Target Format
{report_format.label}: {report_format.section_list}

# Idea / Brief
{read_text(idea_path)}

# Experimental Log / Observations
{read_text(experimental_log_path)}

# LaTeX Template
{read_text(template_path)}

# Report Guidelines
{read_text(guidelines_path)}

Produce the JSON outline now."""

        data = self.llm.generate_json(
            prompt,
            model=model,
            system_instruction=system_instruction,
            temperature=0.4,
        )
        if not isinstance(data, dict):
            raise ValueError("Outline agent expected a JSON object")

        data.setdefault("title", "Untitled Report")
        data.setdefault("abstract_bullets", [])
        data.setdefault("visualization_plan", [])
        data.setdefault("literature_strategy", {"queries": []})
        data.setdefault("section_plan", [])

        write_json(output_path, data)
        self.log("Outline written to %s", output_path)
        return data


def outline_queries(outline: dict[str, Any]) -> list[str]:
    strategy = outline.get("literature_strategy")
    queries: list[Any] = []
    if isinstance(strategy, dict):
        queries = strategy.get("queries") or strategy.get("search_queries") or []
    elif isinstance(strategy, list):
        queries = strategy

    cleaned: list[str] = []
    for query in queries:
        value = str(query).strip()
        if value and value not in cleaned:
            cleaned.append(value)
    return cleaned
