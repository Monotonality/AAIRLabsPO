"""Actriant Research Lab report identifiers and deliverable filenames.

Schema:
    ACTRL-{type}{subtype}{access}-{YYMM}-{SEQ}_{Short-Slug}

Example:
    ACTRL-12P-2612-01_Jewelry-Custom-Order-OS.pdf
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path

from quickreports.utils.text import escape_latex

PREFIX = "ACTRL"

# Compact classification used in published Actriant filenames.
REPORT_TYPES: dict[str, str] = {
    "market-review": "1",
    "unit-economics": "2",
    "white-paper": "3",
    "case-study": "4",
}

REPORT_SUBTYPES: dict[str, str] = {
    "applied-ai": "1",
    "vertical-saas": "2",
    "fintech": "3",
    "ops-workflow": "4",
}

ACCESS_CODES = {"P", "I", "C"}

ACCESS_LABELS = {
    "P": "Public",
    "I": "Internal",
    "C": "Client-Confidential",
}

RELEASE_STATUS_LABELS = {
    "draft": "Draft",
    "internal": "Internal release",
    "approved": "Approved for release",
    "released": "Released",
}


@dataclass(frozen=True)
class ReportId:
    type_code: str
    subtype_code: str
    access: str
    yymm: str
    sequence: int
    slug: str

    @property
    def class_block(self) -> str:
        return f"{self.type_code}{self.subtype_code}{self.access}"

    @property
    def short_id(self) -> str:
        """Citation-friendly ID without the title slug."""

        return f"{PREFIX}-{self.class_block}-{self.yymm}-{self.sequence:02d}"

    @property
    def stem(self) -> str:
        if self.slug:
            return f"{self.short_id}_{self.slug}"
        return self.short_id

    @property
    def pdf_name(self) -> str:
        return f"{self.stem}.pdf"

    @property
    def tex_name(self) -> str:
        return f"{self.stem}.tex"

    def to_dict(self) -> dict[str, str | int]:
        return {
            "id": self.stem,
            "short_id": self.short_id,
            "type_code": self.type_code,
            "subtype_code": self.subtype_code,
            "access": self.access,
            "yymm": self.yymm,
            "sequence": self.sequence,
            "slug": self.slug,
            "pdf_name": self.pdf_name,
            "tex_name": self.tex_name,
        }


def render_release_block(
    report_id: ReportId | None,
    *,
    release_date: str | None = None,
    report_date: str | None = None,
    status: str | None = "released",
) -> str:
    """Title-block line under the manuscript date.

    Example:
        Released 5 December 2026 · ACTRL-21I-2612-01 · Internal

    The short ID is wrapped in ``\\texttt`` so letters such as ``I`` stay
    distinct from digits in the manuscript serif face.
    """

    if report_id is None:
        return ""

    date_text = (release_date or report_date or "").strip()
    if not date_text:
        return ""

    status_key = (status or "released").strip().lower()
    verb = RELEASE_STATUS_LABELS.get(status_key, "Released")
    access = ACCESS_LABELS.get(report_id.access, report_id.access)
    # Keep the short ID in an unbreakable typewriter box so ``ACTRL`` does not
    # split visually (e.g. ``A CTRL``) and capital I stays distinct from digit 1.
    line = (
        f"{escape_latex(verb)} {escape_latex(date_text)}"
        f"\\,$\\cdot$\\,\\mbox{{ID \\texttt{{{escape_latex(report_id.short_id)}}}}}"
        f"\\,$\\cdot$\\,{escape_latex(access)}"
    )
    return f"\\vspace{{0.2em}}\n{{\\footnotesize {line}\\par}}\n"


def slugify_report_title(text: str, *, max_words: int = 6) -> str:
    """Build a short kebab slug from a title or phrase.

    Explicit slugs that already look like ``Jewelry-Custom-Order-OS`` are kept
    intact (aside from illegal characters). Generated slugs use Title-Case words
    and preserve short all-caps tokens such as ``OS`` / ``AI`` / ``IDP``.
    """

    raw = text.strip()
    if not raw:
        return "Report"
    if re.fullmatch(r"[A-Za-z0-9]+(?:-[A-Za-z0-9]+)*", raw):
        return raw

    cleaned = re.sub(r"[^A-Za-z0-9]+", " ", raw).strip()
    words: list[str] = []
    for word in cleaned.split():
        if not word:
            continue
        if word.isupper() and 1 < len(word) <= 4:
            words.append(word)
        else:
            words.append(word[:1].upper() + word[1:].lower())
    if not words:
        return "Report"
    return "-".join(words[:max_words])


def parse_report_date_to_yymm(report_date: str | None, fallback: datetime | None = None) -> str:
    """Convert manuscript dates like '3 December 2026' into YYMM."""

    now = fallback or datetime.now()
    if not report_date:
        return now.strftime("%y%m")

    text = report_date.strip()
    for fmt in ("%d %B %Y", "%d %b %Y", "%Y-%m-%d", "%Y-%m", "%B %Y"):
        try:
            return datetime.strptime(text, fmt).strftime("%y%m")
        except ValueError:
            continue
    match = re.search(r"(20\d{2})", text)
    if match:
        year = match.group(1)[2:]
        months = {
            "jan": "01",
            "feb": "02",
            "mar": "03",
            "apr": "04",
            "may": "05",
            "jun": "06",
            "jul": "07",
            "aug": "08",
            "sep": "09",
            "oct": "10",
            "nov": "11",
            "dec": "12",
        }
        lower = text.lower()
        for name, num in months.items():
            if name in lower:
                return f"{year}{num}"
        return f"{year}{now.strftime('%m')}"
    return now.strftime("%y%m")


def resolve_type_code(value: str | None) -> str:
    if not value:
        return REPORT_TYPES["market-review"]
    key = value.strip().lower()
    if key in REPORT_TYPES:
        return REPORT_TYPES[key]
    if re.fullmatch(r"[1-4]", key):
        return key
    raise ValueError(
        f"Unknown report type {value!r}. Choose one of: {', '.join(sorted(REPORT_TYPES))}"
    )


def resolve_subtype_code(value: str | None) -> str:
    if not value:
        return REPORT_SUBTYPES["vertical-saas"]
    key = value.strip().lower()
    if key in REPORT_SUBTYPES:
        return REPORT_SUBTYPES[key]
    if re.fullmatch(r"[1-4]", key):
        return key
    raise ValueError(
        f"Unknown report subtype {value!r}. Choose one of: "
        f"{', '.join(sorted(REPORT_SUBTYPES))}"
    )


def resolve_access(value: str | None) -> str:
    code = (value or "P").strip().upper()
    if code not in ACCESS_CODES:
        raise ValueError("Access must be one of: P (public), I (internal), C (client)")
    return code


def next_sequence(
    outputs_dir: Path,
    *,
    type_code: str,
    subtype_code: str,
    access: str,
    yymm: str,
) -> int:
    """Return the next free two-digit sequence for a class/month bucket."""

    outputs_dir = Path(outputs_dir)
    if not outputs_dir.is_dir():
        return 1

    prefix = f"{PREFIX}-{type_code}{subtype_code}{access}-{yymm}-"
    used: set[int] = set()
    pattern = re.compile(re.escape(prefix) + r"(\d{2})")
    for path in outputs_dir.iterdir():
        match = pattern.match(path.name)
        if match:
            used.add(int(match.group(1)))
    sequence = 1
    while sequence in used and sequence < 99:
        sequence += 1
    return sequence


def build_report_id(
    *,
    report_type: str | None = None,
    report_subtype: str | None = None,
    access: str | None = "P",
    report_date: str | None = None,
    sequence: int | None = None,
    slug: str | None = None,
    title: str | None = None,
    outputs_dir: Path | str | None = None,
) -> ReportId:
    type_code = resolve_type_code(report_type)
    subtype_code = resolve_subtype_code(report_subtype)
    access_code = resolve_access(access)
    yymm = parse_report_date_to_yymm(report_date)
    if sequence is None:
        sequence = next_sequence(
            Path(outputs_dir or Path.cwd() / "outputs"),
            type_code=type_code,
            subtype_code=subtype_code,
            access=access_code,
            yymm=yymm,
        )
    if sequence < 1 or sequence > 99:
        raise ValueError("sequence must be between 1 and 99")
    resolved_slug = slugify_report_title(slug or title or "Report")
    return ReportId(
        type_code=type_code,
        subtype_code=subtype_code,
        access=access_code,
        yymm=yymm,
        sequence=sequence,
        slug=resolved_slug,
    )
