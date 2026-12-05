from __future__ import annotations

import json
import logging
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from quickreports.agents.base import BaseAgent
from quickreports.formats import ReportFormat
from quickreports.llm.client import LLMClient
from quickreports.utils.files import read_json, read_text, write_json, write_text
from quickreports.utils.latex import compile_latex
from quickreports.utils.text import strip_code_fences

REVIEW_SYSTEM_TEMPLATE = """You are a rigorous, constructive reviewer for an
academic manuscript written for Actriant Research Lab.

Target format: {label}
Required top-level sections, in order: {sections}
Format guidance: {guidance}

Evaluate the manuscript against its guidelines and raw materials. Return JSON
only:
{{"score": <number 0-10>, "summary": "string", "issues": ["string", ...]}}
Focus on factual fidelity, completeness, structure, clarity, and academic tone.
The Actriant brand is the attribution "Actriant Research Lab"; do not ask for a
marketing cover page, logo assets, headers, footers, or a colour scheme. Do not
invent problems; leave issues empty when the draft is acceptable."""

REVISE_SYSTEM_TEMPLATE = """You are the Content Refinement Agent for an academic
manuscript written for Actriant Research Lab.

Target format: {label}
Required top-level sections, in order: {sections}
Format guidance: {guidance}

Revise the LaTeX document to resolve the reviewer's issues while preserving every
verified fact. Return the complete revised LaTeX document only, with no
commentary and no markdown fences. Keep citation keys valid, keep the document
compilable, and preserve the academic layout and the "Actriant Research Lab"
attribution exactly. Do not add a marketing cover page or a colour scheme."""


@dataclass
class RefinementResult:
    final_tex: Path
    pdf: Path | None
    rounds: int
    best_score: float | None
    history: list[dict[str, Any]] = field(default_factory=list)


class RefinementAgent(BaseAgent):
    name = "refinement"

    def __init__(self, llm: LLMClient, logger: logging.Logger | None = None):
        super().__init__(llm, logger)

    def run(
        self,
        *,
        tex_path: Path,
        experimental_log_path: Path,
        citation_map_path: Path,
        guidelines_path: Path,
        work_dir: Path,
        model: str,
        report_format: ReportFormat,
        max_reflections: int = 3,
        compile_pdf: bool = True,
    ) -> RefinementResult:
        work_dir.mkdir(parents=True, exist_ok=True)
        current = read_text(tex_path)
        history: list[dict[str, Any]] = []
        best = current
        best_score: float | None = None
        rounds = 0

        for round_index in range(max_reflections + 1):
            review = self._review(
                current,
                experimental_log_path=experimental_log_path,
                citation_map_path=citation_map_path,
                guidelines_path=guidelines_path,
                model=model,
                report_format=report_format,
            )
            score = _as_score(review.get("score"))
            issues = review.get("issues") or []
            if not isinstance(issues, list):
                issues = [str(issues)]
            rounds = round_index + 1
            history.append(
                {
                    "round": rounds,
                    "score": score,
                    "summary": review.get("summary", ""),
                    "issues": issues,
                }
            )
            self.log("Reflection round %d: score=%s issues=%d", rounds, score, len(issues))

            if score is not None and (best_score is None or score > best_score):
                best = current
                best_score = score

            if not issues or round_index == max_reflections:
                break

            current = self._revise(
                current,
                review,
                experimental_log_path=experimental_log_path,
                guidelines_path=guidelines_path,
                model=model,
                report_format=report_format,
            )

        final_tex = write_text(work_dir / "final_paper.tex", best)
        write_json(work_dir / "refinement_history.json", history)

        pdf = compile_latex(final_tex) if compile_pdf else None
        return RefinementResult(
            final_tex=final_tex,
            pdf=pdf,
            rounds=rounds,
            best_score=best_score,
            history=history,
        )

    def _review(
        self,
        latex: str,
        *,
        experimental_log_path: Path,
        citation_map_path: Path,
        guidelines_path: Path,
        model: str,
        report_format: ReportFormat,
    ) -> dict[str, Any]:
        citations = read_json(citation_map_path, default={}) or {}
        allowed = [
            entry.get("key")
            for entry in citations.values()
            if isinstance(entry, dict) and entry.get("key")
        ]
        system_instruction = REVIEW_SYSTEM_TEMPLATE.format(
            label=report_format.label,
            sections=report_format.section_list,
            guidance=report_format.guidance,
        )
        prompt = f"""# Target Format
{report_format.label}: {report_format.section_list}

# Report Guidelines
{read_text(guidelines_path)}

# Experimental Log (source of truth for numbers)
{read_text(experimental_log_path)}

# Allowed Citation Keys
{", ".join(allowed) if allowed else "(none)"}

# LaTeX Document
{latex}

Review the document and return the JSON verdict."""

        data = self.llm.generate_json(
            prompt,
            model=model,
            system_instruction=system_instruction,
            temperature=0.2,
        )
        if not isinstance(data, dict):
            return {"score": None, "summary": "", "issues": []}
        return data

    def _revise(
        self,
        latex: str,
        review: dict[str, Any],
        *,
        experimental_log_path: Path,
        guidelines_path: Path,
        model: str,
        report_format: ReportFormat,
    ) -> str:
        system_instruction = REVISE_SYSTEM_TEMPLATE.format(
            label=report_format.label,
            sections=report_format.section_list,
            guidance=report_format.guidance,
        )
        prompt = f"""# Target Format
{report_format.label}: {report_format.section_list}

# Report Guidelines
{read_text(guidelines_path)}

# Experimental Log (source of truth for numbers)
{read_text(experimental_log_path)}

# Reviewer Feedback
{json.dumps(review, indent=2, ensure_ascii=False)}

# Current LaTeX Document
{latex}

Return the complete revised LaTeX document."""

        text = self.llm.generate(
            prompt,
            model=model,
            system_instruction=system_instruction,
            temperature=0.4,
        )
        revised = strip_code_fences(text).strip()
        if "\\documentclass" not in revised or "\\end{document}" not in revised:
            self.warn("Revision looked malformed; keeping the previous draft")
            return latex
        if "Actriant Research Lab" in latex and "Actriant Research Lab" not in revised:
            self.warn("Revision dropped the Actriant Research Lab attribution; keeping the previous draft")
            return latex
        return revised + "\n"


def _as_score(value: Any) -> float | None:
    try:
        return float(value)
    except (TypeError, ValueError):
        return None
