"""Academic report formats used by the outline and writing agents."""

from __future__ import annotations

from dataclasses import dataclass

DEFAULT_FORMAT = "imrad"


@dataclass(frozen=True)
class ReportFormat:
    key: str
    label: str
    sections: tuple[str, ...]
    guidance: str

    @property
    def section_list(self) -> str:
        return ", ".join(self.sections)


FORMATS: dict[str, ReportFormat] = {
    "imrad": ReportFormat(
        key="imrad",
        label="IMRaD",
        sections=("Introduction", "Methods", "Results", "Discussion", "Conclusion"),
        guidance=(
            "Use the IMRaD structure. State the problem and contribution in the "
            "Introduction, describe the data and procedure in Methods, report "
            "findings without interpretation in Results, interpret and compare in "
            "Discussion, and close with a short Conclusion."
        ),
    ),
    "literature-review": ReportFormat(
        key="literature-review",
        label="Literature Review",
        sections=(
            "Introduction",
            "Review Methodology",
            "Findings",
            "Discussion",
            "Conclusion",
        ),
        guidance=(
            "Write a structured literature review. Define the scope and research "
            "questions in the Introduction, document search and inclusion criteria "
            "in Review Methodology, organise the evidence thematically in Findings, "
            "discuss tensions and gaps in Discussion, and state implications in the "
            "Conclusion. Synthesise rather than summarise paper by paper."
        ),
    ),
    "case-study": ReportFormat(
        key="case-study",
        label="Case Study",
        sections=(
            "Introduction",
            "Background",
            "Case Description",
            "Analysis",
            "Lessons Learned",
            "Conclusion",
        ),
        guidance=(
            "Write an analytical case study. Frame the question in the Introduction, "
            "give organisational and technical context in Background, describe the "
            "intervention and evidence in Case Description, analyse causes and "
            "outcomes in Analysis, generalise carefully in Lessons Learned, and close "
            "with a short Conclusion."
        ),
    ),
    "brief-report": ReportFormat(
        key="brief-report",
        label="Brief Report",
        sections=("Introduction", "Methods", "Results", "Discussion"),
        guidance=(
            "Write a concise brief report of roughly 2-4 pages. Keep the Introduction "
            "tight, make Methods reproducible, report only the most important Results, "
            "and use Discussion for interpretation and limitations. Omit a separate "
            "Conclusion section."
        ),
    ),
}


def get_format(key: str) -> ReportFormat:
    normalised = (key or DEFAULT_FORMAT).strip().lower()
    try:
        return FORMATS[normalised]
    except KeyError as exc:
        options = ", ".join(sorted(FORMATS))
        raise ValueError(f"Unknown report format {key!r}. Choose one of: {options}") from exc
