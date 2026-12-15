"""Build DOCX (and PDF if possible) fragments for the article pack."""

from __future__ import annotations

import re
import subprocess
from pathlib import Path

from docx import Document
from docx.shared import Pt

ROOT = Path(__file__).resolve().parents[1]
ARTICLE = ROOT / "article"


def md_to_paragraphs(text: str) -> list[tuple[str, str]]:
    """Return list of (style, text) where style is heading1/heading2/normal."""
    rows: list[tuple[str, str]] = []
    for raw in text.splitlines():
        line = raw.rstrip()
        if not line.strip():
            rows.append(("blank", ""))
            continue
        if line.startswith("# "):
            rows.append(("h1", line[2:].strip()))
        elif line.startswith("## "):
            rows.append(("h2", line[3:].strip()))
        elif line.startswith("### "):
            rows.append(("h3", line[4:].strip()))
        else:
            # strip simple markdown emphasis markers for DOCX plain text
            cleaned = re.sub(r"\*\*(.+?)\*\*", r"\1", line)
            cleaned = re.sub(r"`([^`]+)`", r"\1", cleaned)
            rows.append(("p", cleaned))
    return rows


def write_docx(md_path: Path, docx_path: Path) -> None:
    doc = Document()
    style = doc.styles["Normal"]
    style.font.name = "Times New Roman"
    style.font.size = Pt(11)
    for kind, text in md_to_paragraphs(md_path.read_text(encoding="utf-8")):
        if kind == "blank":
            doc.add_paragraph("")
        elif kind == "h1":
            doc.add_heading(text, level=1)
        elif kind == "h2":
            doc.add_heading(text, level=2)
        elif kind == "h3":
            doc.add_heading(text, level=3)
        else:
            doc.add_paragraph(text)
    docx_path.parent.mkdir(parents=True, exist_ok=True)
    doc.save(docx_path)


def try_pdf(docx_path: Path, pdf_path: Path) -> bool:
    # Prefer pandoc from markdown when available
    md = docx_path.with_suffix(".md")
    if md.exists():
        try:
            subprocess.run(
                ["pandoc", str(md), "-o", str(pdf_path)],
                check=True,
                capture_output=True,
                text=True,
            )
            return pdf_path.exists()
        except (FileNotFoundError, subprocess.CalledProcessError):
            pass
    return False


def main() -> None:
    pairs = [
        ("ECN-PharmaCytoSim-manuscript.md", "ECN-PharmaCytoSim-manuscript.docx"),
        ("TITLE-PAGE-author-details.md", "TITLE-PAGE-author-details.docx"),
        ("abstract.md", "abstract.docx"),
        ("keywords.md", "keywords.docx"),
        ("highlights.md", "highlights.docx"),
        ("cover-letter.md", "cover-letter.docx"),
        ("declarations.md", "declaration.docx"),
        ("novelty-statement.md", "novelty-statement.docx"),
    ]
    for src, dst in pairs:
        write_docx(ARTICLE / src, ARTICLE / dst)
        print("wrote", dst)
    # journal-choice alias used by some packs
    (ARTICLE / "journal-choice.md").write_text(
        (ARTICLE / "JOURNAL.md").read_text(encoding="utf-8"),
        encoding="utf-8",
    )
    pdf_ok = try_pdf(ARTICLE / "ECN-PharmaCytoSim-manuscript.docx", ARTICLE / "ECN-PharmaCytoSim-manuscript.pdf")
    print("pdf", pdf_ok)


if __name__ == "__main__":
    main()
