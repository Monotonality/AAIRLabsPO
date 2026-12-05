from __future__ import annotations

import re
import time
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from quickreports.utils.files import slugify


def _normalise_entry_type(value: Any) -> str:
    name = str(value or "article").strip().lower()
    if name in BIBTEX_TYPES:
        return name
    aliases = {
        "journal": "article",
        "paper": "article",
        "conference": "inproceedings",
        "report": "techreport",
        "web": "misc",
        "website": "misc",
        "dataset": "misc",
        "census": "misc",
        "news": "misc",
    }
    return aliases.get(name, "misc")

SEARCH_URL = "https://api.semanticscholar.org/graph/v1/paper/search"
OPENALEX_SEARCH_URL = "https://api.openalex.org/works"
PAPER_FIELDS = (
    "paperId,title,abstract,year,authors,venue,citationCount,externalIds,url"
)
# Polite OpenAlex pool; no API key required.
OPENALEX_MAILTO = "research@actriant.com"


BIBTEX_TYPES = {
    "article",
    "book",
    "inbook",
    "incollection",
    "inproceedings",
    "manual",
    "mastersthesis",
    "misc",
    "phdthesis",
    "proceedings",
    "techreport",
    "unpublished",
}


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
    entry_type: str = "article"
    note: str = ""
    doi: str = ""
    publisher: str = ""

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
            entry_type=_normalise_entry_type(data.get("entry_type") or data.get("type")),
            note=(data.get("note") or "").strip(),
            doi=(data.get("doi") or "").strip(),
            publisher=(data.get("publisher") or "").strip(),
        )

    @classmethod
    def from_source(cls, data: dict[str, Any]) -> "Paper":
        """Build a paper from one manual source-pack entry."""
        if not isinstance(data, dict):
            raise ValueError("Each source must be a JSON object")
        title = str(data.get("title") or "").strip()
        if not title:
            raise ValueError("Each source needs a non-empty title")

        raw_authors = data.get("authors") or data.get("author") or []
        if isinstance(raw_authors, str):
            raw_authors = [raw_authors]
        authors: list[str] = []
        for author in raw_authors:
            if isinstance(author, dict):
                name = str(author.get("name") or "").strip()
            else:
                name = str(author).strip()
            if name:
                authors.append(name)

        year = data.get("year")
        if isinstance(year, str) and year.strip().isdigit():
            year = int(year.strip())

        source_type = data.get("entry_type") or data.get("type") or "misc"
        return cls(
            paper_id="",
            title=title,
            abstract=str(data.get("abstract") or "").strip(),
            year=int(year) if year else None,
            authors=authors,
            venue=str(data.get("venue") or data.get("publisher") or "").strip(),
            url=str(data.get("url") or "").strip(),
            external_ids={"source": "manual"},
            entry_type=_normalise_entry_type(source_type),
            note=str(data.get("note") or "").strip(),
            doi=str(data.get("doi") or "").strip(),
            publisher=str(data.get("publisher") or "").strip(),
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
            "entry_type": self.entry_type,
            "note": self.note,
            "doi": self.doi,
            "publisher": self.publisher,
        }


class ScholarError(RuntimeError):
    pass


def _http_get_json(
    url: str,
    *,
    params: dict[str, Any],
    headers: dict[str, str] | None = None,
    timeout: int = 30,
    error_label: str = "Literature search",
) -> dict[str, Any]:
    try:
        import requests
    except ImportError as exc:  # pragma: no cover - depends on environment
        raise ScholarError(
            "requests is required for literature search: pip install requests"
        ) from exc

    last_error: Exception | None = None
    for attempt in range(3):
        try:
            response = requests.get(
                url,
                params=params,
                headers=headers or {"User-Agent": "ActriantQuickReports/0.1"},
                timeout=timeout,
            )
            if response.status_code == 429:
                time.sleep(2 ** attempt)
                continue
            response.raise_for_status()
            payload = response.json()
            if not isinstance(payload, dict):
                raise ScholarError(f"{error_label} returned a non-object payload")
            return payload
        except Exception as exc:  # noqa: BLE001 - retried below
            last_error = exc
            time.sleep(2 ** attempt)

    raise ScholarError(f"{error_label} request failed: {last_error}")


def _abstract_from_inverted_index(index: dict[str, Any] | None) -> str:
    if not isinstance(index, dict) or not index:
        return ""
    positions: list[tuple[int, str]] = []
    for word, locs in index.items():
        if not isinstance(locs, list):
            continue
        for loc in locs:
            try:
                positions.append((int(loc), str(word)))
            except (TypeError, ValueError):
                continue
    positions.sort(key=lambda item: item[0])
    return " ".join(word for _, word in positions)


class SemanticScholarClient:
    def __init__(self, api_key: str | None = None, timeout: int = 30):
        self.api_key = api_key
        self.timeout = timeout

    def search(self, query: str, limit: int = 8) -> list[Paper]:
        if not query.strip():
            return []
        headers = {"User-Agent": "ActriantQuickReports/0.1"}
        if self.api_key:
            headers["x-api-key"] = self.api_key
        payload = _http_get_json(
            SEARCH_URL,
            params={
                "query": query,
                "limit": max(1, min(limit, 100)),
                "fields": PAPER_FIELDS,
            },
            headers=headers,
            timeout=self.timeout,
            error_label="Semantic Scholar",
        )
        return [Paper.from_dict(item) for item in payload.get("data") or []]


class OpenAlexClient:
    """OpenAlex works search — open data, no API key required."""

    def __init__(self, mailto: str = OPENALEX_MAILTO, timeout: int = 30):
        self.mailto = mailto
        self.timeout = timeout

    def search(self, query: str, limit: int = 8) -> list[Paper]:
        if not query.strip():
            return []
        params: dict[str, Any] = {
            "search": query,
            "per_page": max(1, min(limit, 50)),
            "sort": "relevance_score:desc",
        }
        if self.mailto:
            params["mailto"] = self.mailto
        payload = _http_get_json(
            OPENALEX_SEARCH_URL,
            params=params,
            headers={
                "User-Agent": f"ActriantQuickReports/0.1 (mailto:{self.mailto})",
                "Accept": "application/json",
            },
            timeout=self.timeout,
            error_label="OpenAlex",
        )
        return [
            paper
            for item in payload.get("results") or []
            if isinstance(item, dict)
            for paper in [_paper_from_openalex(item)]
            if paper is not None
        ]


def _paper_from_openalex(item: dict[str, Any]) -> Paper | None:
    title = (item.get("display_name") or item.get("title") or "").strip()
    if not title:
        return None

    raw_authors: list[str] = []
    for authorship in item.get("authorships") or []:
        if not isinstance(authorship, dict):
            continue
        author = authorship.get("author") or {}
        name = ""
        if isinstance(author, dict):
            name = str(author.get("display_name") or "").strip()
        if not name:
            name = str(authorship.get("raw_author_name") or "").strip()
        if name:
            raw_authors.append(name)
    authors = clean_author_names(raw_authors)

    venue = ""
    primary = item.get("primary_location") or {}
    if isinstance(primary, dict):
        source = primary.get("source") or {}
        if isinstance(source, dict):
            venue = str(source.get("display_name") or "").strip()
        if not venue:
            venue = str(primary.get("landing_page_url") or "").strip()
    # Never promote a bare URL (especially a DOI link) into the venue field.
    if venue.lower().startswith(("http://", "https://", "doi.org/")):
        venue = ""

    openalex_id = str(item.get("id") or "").rstrip("/").split("/")[-1]
    doi = str(item.get("doi") or "").replace("https://doi.org/", "").strip()
    if doi.lower().startswith("doi:"):
        doi = doi[4:].strip()
    url = ""
    if isinstance(primary, dict):
        url = str(primary.get("landing_page_url") or "").strip()
    if not url and doi:
        url = f"https://doi.org/{doi}"
    if not url and openalex_id:
        url = f"https://openalex.org/{openalex_id}"

    year = item.get("publication_year")
    try:
        year_int = int(year) if year is not None else None
    except (TypeError, ValueError):
        year_int = None

    return Paper(
        paper_id=openalex_id,
        title=title,
        abstract=_abstract_from_inverted_index(item.get("abstract_inverted_index")),
        year=year_int,
        authors=authors,
        venue=venue,
        citation_count=int(item.get("cited_by_count") or 0),
        url=url,
        external_ids={"openalex": openalex_id, **({"doi": doi} if doi else {})},
        entry_type="article",
        doi=doi,
    )


def load_manual_sources(path: Path | str | None) -> list[Paper]:
    """Load curated citations from a sources.json list (open/manual pack)."""

    if path is None:
        return []
    path = Path(path)
    if not path.is_file():
        return []

    from quickreports.utils.files import read_json

    raw = read_json(path, default=[])
    if isinstance(raw, dict):
        raw = raw.get("sources") or raw.get("papers") or []
    if not isinstance(raw, list):
        raise ScholarError(f"Manual sources file must be a JSON list: {path}")

    papers: list[Paper] = []
    for index, item in enumerate(raw):
        try:
            paper = Paper.from_source(item)
        except ValueError as exc:
            raise ScholarError(f"Invalid source at index {index} in {path}: {exc}") from exc
        if not paper.paper_id:
            paper.paper_id = f"manual-{index + 1}"
        papers.append(paper)
    return papers


def default_literature_client(scholar_api_key: str | None = None):
    """Prefer Semantic Scholar when a key is set; otherwise use open OpenAlex."""

    if scholar_api_key:
        return SemanticScholarClient(api_key=scholar_api_key)
    return OpenAlexClient()


def cutoff_year(research_cutoff: str | None, default: int | None = None) -> int | None:
    if not research_cutoff:
        return default
    match = re.match(r"^(\d{4})", research_cutoff.strip())
    return int(match.group(1)) if match else default


_INSTITUTION_AUTHOR_RE = re.compile(
    r"("
    r"universit|universytet|college|institute|institut|"
    # English "academy" and Ukrainian/Russian latinizations "akademiya".
    r"academ|akadem|school of|\binc\.?\b|\bltd\.?\b|\bllc\.?\b|gmbh|"
    r"\bcorp\.?\b|foundation|ministry|department of|"
    r"університет|университет|академі|інститут|институт|\bВНЗ\b|\bVNZ\b"
    r")",
    re.IGNORECASE,
)

# Ukrainian/Russian letters that NFKD does not fold into ASCII.
_CYRILLIC_TO_LATIN = str.maketrans(
    {
        "А": "A",
        "Б": "B",
        "В": "V",
        "Г": "H",
        "Ґ": "G",
        "Д": "D",
        "Е": "E",
        "Ё": "E",
        "Є": "Ye",
        "Ж": "Zh",
        "З": "Z",
        "И": "Y",
        "І": "I",
        "Ї": "Yi",
        "Й": "Y",
        "К": "K",
        "Л": "L",
        "М": "M",
        "Н": "N",
        "О": "O",
        "П": "P",
        "Р": "R",
        "С": "S",
        "Т": "T",
        "У": "U",
        "Ф": "F",
        "Х": "Kh",
        "Ц": "Ts",
        "Ч": "Ch",
        "Ш": "Sh",
        "Щ": "Shch",
        "Ъ": "",
        "Ы": "Y",
        "Ь": "",
        "Э": "E",
        "Ю": "Yu",
        "Я": "Ya",
        "а": "a",
        "б": "b",
        "в": "v",
        "г": "h",
        "ґ": "g",
        "д": "d",
        "е": "e",
        "ё": "e",
        "є": "ye",
        "ж": "zh",
        "з": "z",
        "и": "y",
        "і": "i",
        "ї": "yi",
        "й": "y",
        "к": "k",
        "л": "l",
        "м": "m",
        "н": "n",
        "о": "o",
        "п": "p",
        "р": "r",
        "с": "s",
        "т": "t",
        "у": "u",
        "ф": "f",
        "х": "kh",
        "ц": "ts",
        "ч": "ch",
        "ш": "sh",
        "щ": "shch",
        "ъ": "",
        "ы": "y",
        "ь": "",
        "э": "e",
        "ю": "yu",
        "я": "ya",
    }
)


def latinize_for_bibtex(text: str) -> str:
    """Fold accented Latin and transliterate Cyrillic so T1/pdflatex stays clean.

    Never substitutes ``?`` placeholders for unknown letters.
    """

    import unicodedata

    text = text.translate(_CYRILLIC_TO_LATIN)
    replacements = {
        "\u2013": "-",
        "\u2014": "--",
        "\u2018": "'",
        "\u2019": "'",
        "\u201c": '"',
        "\u201d": '"',
        "\u2026": "...",
        "\u00a0": " ",
        "\u2212": "-",
        "\u00b7": "-",
    }
    for src, dst in replacements.items():
        text = text.replace(src, dst)
    normalized = unicodedata.normalize("NFKD", text)
    out: list[str] = []
    for char in normalized:
        if unicodedata.category(char).startswith("M"):
            continue
        if ord(char) < 128:
            out.append(char)
        # Drop residual non-ASCII rather than emitting "?" artefacts.
    collapsed = re.sub(r"\s+", " ", "".join(out)).strip()
    return collapsed


def is_institutional_author(name: str) -> bool:
    """True when an OpenAlex authorship looks like an organisation, not a person."""

    text = name.strip()
    if not text:
        return True
    if _INSTITUTION_AUTHOR_RE.search(text):
        return True
    # Long quoted strings are almost always affiliations dumped into author.
    if len(text) >= 40 and ('"' in text or "«" in text or "»" in text):
        return True
    return False


def clean_author_names(authors: list[str]) -> list[str]:
    cleaned: list[str] = []
    for raw in authors:
        name = latinize_for_bibtex(str(raw or "").strip())
        if not name or is_institutional_author(name):
            continue
        # Institutional Ukrainian names become empty-ish after aggressive filters;
        # also drop names that lost all letters.
        if not re.search(r"[A-Za-z]", name):
            continue
        cleaned.append(name)
    return cleaned


def _clean_bib_field(value: str) -> str:
    cleaned = latinize_for_bibtex(re.sub(r"(?<!\\)[{}]", "", value).strip())
    out: list[str] = []
    index = 0
    while index < len(cleaned):
        char = cleaned[index]
        if char == "\\" and index + 1 < len(cleaned):
            out.append(cleaned[index : index + 2])
            index += 2
            continue
        if char in "&%#$":
            out.append(f"\\{char}")
        elif char == "_":
            out.append("\\_")
        else:
            out.append(char)
        index += 1
    return "".join(out)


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
    authors = " and ".join(clean_author_names(paper.authors)) or "Unknown"
    entry_type = _normalise_entry_type(paper.entry_type)
    lines = [
        f"@{entry_type}{{{key},",
        f"  title = {{{_clean_bib_field(paper.title)}}},",
        f"  author = {{{_clean_bib_field(authors)}}},",
    ]
    if paper.year:
        lines.append(f"  year = {{{paper.year}}},")
    if paper.venue:
        field = "journal" if entry_type == "article" else "howpublished"
        lines.append(f"  {field} = {{{_clean_bib_field(paper.venue)}}},")
    if paper.publisher and entry_type != "article":
        lines.append(f"  publisher = {{{_clean_bib_field(paper.publisher)}}},")
    doi = _normalise_doi(paper.doi)
    if doi:
        # DOIs keep raw underscores; escaping them produces visible \_ artefacts.
        lines.append(f"  doi = {{{latinize_for_bibtex(doi)}}},")
    url = (paper.url or "").strip()
    # Avoid printing both \doi{...} and a redundant https://doi.org/... URL,
    # which hyperref/PDF viewers often render as a doubled or line-broken link.
    if url and not (doi and _is_doi_url(url, doi)):
        lines.append(f"  url = {{{url}}},")
    if paper.note and not is_pipeline_instruction_note(paper.note):
        lines.append(f"  note = {{{_clean_bib_field(paper.note)}}},")
    lines.append("}")
    return "\n".join(lines)


def _normalise_doi(doi: str | None) -> str:
    text = (doi or "").strip()
    if not text:
        return ""
    lowered = text.lower()
    for prefix in ("https://doi.org/", "http://doi.org/", "doi.org/", "doi:"):
        if lowered.startswith(prefix):
            text = text[len(prefix) :].strip()
            break
    return text


def _is_doi_url(url: str, doi: str) -> bool:
    lowered = url.strip().lower().rstrip("/")
    target = f"https://doi.org/{doi.strip()}".lower().rstrip("/")
    alt = f"http://doi.org/{doi.strip()}".lower().rstrip("/")
    return lowered in {target, alt} or lowered.endswith("/" + doi.strip().lower())


_PIPELINE_NOTE_MARKERS = (
    "placeholder curated",
    "openalex will enrich",
    "pipeline note",
    "for the literature stage",
    "do not cite",
)


def is_pipeline_instruction_note(note: str) -> bool:
    """True for internal pack notes that must not appear in the bibliography."""

    lowered = (note or "").strip().lower()
    if not lowered:
        return False
    return any(marker in lowered for marker in _PIPELINE_NOTE_MARKERS)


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
