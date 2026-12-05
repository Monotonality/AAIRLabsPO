"""Optional report metadata loaded from raw-materials ``metadata.json``."""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from quickreports.authors import Author, load_authors
from quickreports.utils.files import read_json


@dataclass
class ReportMetadata:
    authors: list[Author] = field(default_factory=list)
    report_type: str | None = None
    report_subtype: str | None = None
    access: str | None = None
    slug: str | None = None
    sequence: int | None = None
    report_date: str | None = None
    release_date: str | None = None
    release_status: str | None = None
    title: str | None = None

    @classmethod
    def from_dict(cls, data: dict[str, Any] | None) -> "ReportMetadata":
        data = data or {}
        naming = data.get("naming") if isinstance(data.get("naming"), dict) else {}
        release = data.get("release") if isinstance(data.get("release"), dict) else {}
        sequence = naming.get("sequence", data.get("sequence"))
        seq_int: int | None
        try:
            seq_int = int(sequence) if sequence is not None else None
        except (TypeError, ValueError):
            seq_int = None
        report_date = data.get("report_date") or data.get("date")
        release_date = (
            release.get("date")
            or data.get("release_date")
            or report_date
        )
        release_status = (
            release.get("status")
            or data.get("release_status")
            or "released"
        )
        return cls(
            authors=load_authors(data.get("authors")),
            report_type=(
                naming.get("type")
                or data.get("report_type")
                or data.get("type")
            ),
            report_subtype=(
                naming.get("subtype")
                or data.get("report_subtype")
                or data.get("subtype")
            ),
            access=naming.get("access") or data.get("access"),
            slug=naming.get("slug") or data.get("slug"),
            sequence=seq_int,
            report_date=report_date,
            release_date=release_date,
            release_status=str(release_status).strip().lower() if release_status else "released",
            title=data.get("title"),
        )


def load_metadata(path: Path | str | None) -> ReportMetadata:
    if path is None:
        return ReportMetadata()
    path = Path(path)
    if not path.is_file():
        return ReportMetadata()
    raw = read_json(path, default={})
    if not isinstance(raw, dict):
        raise ValueError(f"metadata.json must be a JSON object: {path}")
    return ReportMetadata.from_dict(raw)
