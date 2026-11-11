"""Full-text search across synthetic or de-identified PDF clinical notes."""

from __future__ import annotations

from collections.abc import Iterable
from dataclasses import dataclass
from pathlib import Path

try:  # pypdf is the maintained successor to PyPDF2
    from pypdf import PdfReader
except ImportError:  # pragma: no cover - fallback for older environments
    from PyPDF2 import PdfReader  # type: ignore


@dataclass(frozen=True)
class PageMatch:
    page: int
    keyword: str
    text: str

    def as_dict(self) -> dict:
        return {"page": self.page, "keyword": self.keyword, "text": self.text}


def extract_pages(pdf_path: str | Path) -> list[str]:
    """Return the text of every page, preserving page order."""
    path = Path(pdf_path)
    if not path.is_file():
        return []
    with path.open("rb") as handle:
        reader = PdfReader(handle)
        pages: list[str] = []
        for page in reader.pages:
            try:
                pages.append(page.extract_text() or "")
            except Exception:
                pages.append("")
        return pages


def search_pages(pages: Iterable[str], keyword: str) -> list[PageMatch]:
    needle = (keyword or "").strip().lower()
    if not needle:
        return []
    matches: list[PageMatch] = []
    for index, text in enumerate(pages, start=1):
        if needle in text.lower():
            matches.append(PageMatch(page=index, keyword=keyword, text=text))
    return matches


def search_pdf(pdf_path: str | Path, keyword: str) -> list[PageMatch]:
    return search_pages(extract_pages(pdf_path), keyword)


def search_patient_notes(data_root: str | Path, patient_id: str, keyword: str) -> list[PageMatch]:
    """Search ``<data_root>/<patient_id>/notater.pdf``."""
    return search_pdf(Path(data_root) / patient_id / "notater.pdf", keyword)


def format_page_matches(matches: list[PageMatch]) -> str:
    if not matches:
        return "No matching pages found."
    lines = [f"{len(matches)} matching page(s)"]
    for match in matches:
        snippet = " ".join(match.text.split())
        if len(snippet) > 220:
            snippet = snippet[:217] + "..."
        lines.append(f"- page {match.page}: {snippet}")
    return "\n".join(lines)
