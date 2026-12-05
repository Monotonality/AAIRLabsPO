"""Title-page author blocks for Actriant Research Lab manuscripts."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from quickreports.utils.text import escape_latex


@dataclass(frozen=True)
class Author:
    name: str
    title: str
    email: str = ""

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "Author":
        name = str(data.get("name") or "").strip()
        if not name:
            raise ValueError("Each author needs a non-empty name")
        return cls(
            name=name,
            title=str(data.get("title") or data.get("role") or "").strip(),
            email=str(data.get("email") or "").strip(),
        )


def load_authors(raw: Any) -> list[Author]:
    if not raw:
        return []
    if not isinstance(raw, list):
        raise ValueError("metadata authors must be a list")
    return [Author.from_dict(item) for item in raw if isinstance(item, dict)]


def render_author_block(authors: list[Author], *, columns: int = 2) -> str:
    """Render authors as stacked name/title/email cells, then the lab byline.

    People stay grouped per column; the organisation sits beneath the grid.
    """

    if not authors:
        return (
            "{\\large Actriant Research Lab\\par}\n"
            "{\\small Actriant LLC \\quad | \\quad Technical Report\\par}"
        )

    cols = max(1, min(columns, len(authors)))
    # Build "@{}c@{\hspace{1.6em}}c@{}" style spacing between columns.
    if cols == 1:
        tabular_spec = "@{}c@{}"
    else:
        parts = ["@{}"]
        for index in range(cols):
            parts.append("c")
            if index < cols - 1:
                parts.append("@{\\hspace{1.6em}}")
        parts.append("@{}")
        tabular_spec = "".join(parts)

    rows: list[str] = []
    for start in range(0, len(authors), cols):
        chunk = authors[start : start + cols]
        while len(chunk) < cols:
            chunk.append(Author(name="", title="", email=""))

        names = " & ".join(
            f"{{\\large {escape_latex(author.name)}}}" if author.name else ""
            for author in chunk
        )
        titles = " & ".join(
            f"{{\\small {escape_latex(author.title)}}}" if author.title else ""
            for author in chunk
        )
        emails = " & ".join(
            f"{{\\small {escape_latex(author.email)}}}" if author.email else ""
            for author in chunk
        )
        # Extra row gap before the next author row when more people follow.
        trailing = " \\\\[0.9em]" if start + cols < len(authors) else ""
        rows.append(
            f"    {names} \\\\[0.25em]\n"
            f"    {titles} \\\\[0.15em]\n"
            f"    {emails}{trailing}"
        )

    body = "\n".join(rows)
    return (
        f"\\begin{{tabular}}{{{tabular_spec}}}\n"
        f"{body}\n"
        "\\end{tabular}\\par\n"
        "\\vspace{0.75em}\n"
        "{\\large Actriant Research Lab\\par}\n"
        "{\\small Actriant LLC \\quad | \\quad Technical Report\\par}"
    )


def pdf_author_string(authors: list[Author]) -> str:
    if not authors:
        return "Actriant Research Lab"
    names = [author.name for author in authors if author.name]
    if not names:
        return "Actriant Research Lab"
    if len(names) == 1:
        return f"{names[0]}, Actriant Research Lab"
    if len(names) == 2:
        return f"{names[0]} and {names[1]}, Actriant Research Lab"
    return f"{', '.join(names[:-1])}, and {names[-1]}, Actriant Research Lab"
