from __future__ import annotations

import re
import time
from dataclasses import dataclass, field
from typing import Any

from quickreports.utils.files import slugify

SEARCH_URL = "https://api.semanticscholar.org/graph/v1/paper/search"
PAPER_FIELDS = (
    "paperId,title,abstract,year,authors,venue,citationCount,externalIds,url"
)


@dataclass
class Paper:
    paper_id: str
    title: str
    abstract: str = ""
    year: int | None = None
    authors: list[str] = field(default_factory=list)
    venue: str = ""
    citation_count: int = 0
    url: str = ""
    external_ids: dict[str, Any] = field(default_factory=dict)

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "Paper":
        authors = [
            author.get("name", "").strip()
            for author in (data.get("authors") or [])
            if author.get("name")
        ]
        return cls(
            paper_id=data.get("paperId") or "",
            title=(data.get("title") or "").strip(),
            abstract=(data.get("abstract") or "").strip(),
            year=data.get("year"),
            authors=authors,
            venue=(data.get("venue") or "").strip(),
            citation_count=int(data.get("citationCount") or 0),
            url=(data.get("url") or "").strip(),
            external_ids=data.get("externalIds") or {},
        )

    def to_dict(self) -> dict[str, Any]:
        return {
            "paper_id": self.paper_id,
            "title": self.title,
            "abstract": self.abstract,
            "year": self.year,
            "authors": self.authors,
            "venue": self.venue,
            "citation_count": self.citation_count,
            "url": self.url,
            "external_ids": self.external_ids,
        }


class ScholarError(RuntimeError):
    pass


class SemanticScholarClient:
    def __init__(self, api_key: str | None = None, timeout: int = 30):
        self.api_key = api_key
        self.timeout = timeout

    def _request(self, params: dict[str, Any]) -> dict[str, Any]:
        try:
            import requests
        except ImportError as exc:  # pragma: no cover - depends on environment
            raise ScholarError(
                "requests is required for literature search: pip install requests"
            ) from exc

        headers = {"User-Agent": "ActriantQuickReports/0.1"}
        if self.api_key:
            headers["x-api-key"] = self.api_key

        last_error: Exception | None = None
        for attempt in range(3):
            try:
                response = requests.get(
                    SEARCH_URL,
                    params=params,
                    headers=headers,
                    timeout=self.timeout,
                )
                if response.status_code == 429:
                    time.sleep(2 ** attempt)
                    continue
                response.raise_for_status()
                return response.json()
            except Exception as exc:  # noqa: BLE001 - retried below
                last_error = exc
                time.sleep(2 ** attempt)

        raise ScholarError(f"Semantic Scholar request failed: {last_error}")

    def search(self, query: str, limit: int = 8) -> list[Paper]:
        if not query.strip():
            return []
        payload = self._request(
            {"query": query, "limit": max(1, min(limit, 100)), "fields": PAPER_FIELDS}
        )
        return [Paper.from_dict(item) for item in payload.get("data") or []]


def cutoff_year(research_cutoff: str | None, default: int | None = None) -> int | None:
    if not research_cutoff:
        return default
    match = re.match(r"^(\d{4})", research_cutoff.strip())
    return int(match.group(1)) if match else default


def _clean_bib_field(value: str) -> str:
    return re.sub(r"(?<!\\)[{}]", "", value).strip()


def _first_word(text: str) -> str:
    match = re.search(r"[A-Za-z0-9]+", text)
    return match.group(0).lower() if match else "ref"


def citation_key(paper: Paper, used: set[str] | None = None) -> str:
    used = used if used is not None else set()
    surname = "anon"
    if paper.authors:
        surname = paper.authors[0].split()[-1]
    base = slugify(f"{surname}-{paper.year or 'nd'}-{_first_word(paper.title)}")
    key = base
    suffix = 2
    while key in used:
        key = f"{base}-{suffix}"
        suffix += 1
    used.add(key)
    return key


def to_bibtex(paper: Paper, key: str) -> str:
    authors = " and ".join(paper.authors) if paper.authors else "Unknown"
    lines = [
        f"@article{{{key},",
        f"  title = {{{_clean_bib_field(paper.title)}}},",
        f"  author = {{{_clean_bib_field(authors)}}},",
    ]
    if paper.year:
        lines.append(f"  year = {{{paper.year}}},")
    if paper.venue:
        lines.append(f"  journal = {{{_clean_bib_field(paper.venue)}}},")
    if paper.url:
        lines.append(f"  url = {{{paper.url}}},")
    lines.append("}")
    return "\n".join(lines)


@dataclass
class CitationEntry:
    key: str
    paper: Paper

    def to_dict(self) -> dict[str, Any]:
        return {"key": self.key, **self.paper.to_dict()}


def collect_citations(
    papers: list[Paper],
    max_papers: int = 40,
) -> list[CitationEntry]:
    used: set[str] = set()
    entries: list[CitationEntry] = []
    seen: set[str] = set()
    for paper in papers:
        identity = paper.paper_id or paper.title.lower()
        if identity in seen or not paper.title:
            continue
        seen.add(identity)
        entries.append(CitationEntry(citation_key(paper, used), paper))
        if len(entries) >= max_papers:
            break
    return entries
