"""Convert any source file to Markdown string.

Dispatches on file suffix:
- .md: read as-is
- .html/.htm: BeautifulSoup + markdownify
- .pdf: pymupdf4llm (default) or docling (for files in settings.docling_files)
- .png: look up in transcripts dict
"""

import logging
from pathlib import Path

from ecr.config import get_settings

logger = logging.getLogger(__name__)


def load_markdown(path: Path, transcripts: dict[str, dict]) -> tuple[str, int | None]:
    """Convert a source file to Markdown.

    Args:
        path: Path to the source file.
        transcripts: Dict mapping relative paths to transcript dicts for PNG files.

    Returns:
        Tuple of (markdown_text, page_count_or_None).
    """
    suffix = path.suffix.lower()

    if suffix == ".md":
        return _load_md(path)
    elif suffix in (".html", ".htm"):
        return _load_html(path)
    elif suffix == ".pdf":
        return _load_pdf(path)
    elif suffix == ".png":
        return _load_png(path, transcripts)
    else:
        logger.warning("Unknown file type %s for %s", suffix, path)
        return "", None


def _load_md(path: Path) -> tuple[str, int | None]:
    """Load a Markdown file as-is."""
    text = path.read_text(encoding="utf-8")
    return text, None


def _load_html(path: Path) -> tuple[str, int | None]:
    """Load an HTML file and convert to Markdown."""
    from bs4 import BeautifulSoup
    from markdownify import markdownify

    html = path.read_text(encoding="utf-8")
    soup = BeautifulSoup(html, "lxml")

    # Remove unwanted elements
    for tag in soup.find_all(["style", "script", "nav", "footer"]):
        tag.decompose()

    # Replace .w blocks with blockquote starting "ATTENTION — "
    for w_block in soup.find_all(class_="w"):
        blockquote = soup.new_tag("blockquote")
        strong = soup.new_tag("strong")
        strong.string = "ATTENTION — "
        blockquote.append(strong)
        # Move all children from w_block to blockquote
        for child in list(w_block.children):
            blockquote.append(child.extract())
        w_block.replace_with(blockquote)

    # Keep <p class="meta"> (it holds Réf./Date/Véhicule)
    # No action needed, we just don't remove it

    # Find main content
    node = soup.find("main") or soup.body
    if not node:
        return "", None

    md = markdownify(str(node), heading_style="ATX")

    # Prepend title if no H1
    title_tag = soup.find("title")
    if title_tag and not md.startswith("# "):
        title = title_tag.get_text().strip()
        if title:
            md = f"# {title}\n\n{md}"

    return md.strip(), None


def _load_pdf(path: Path) -> tuple[str, int | None]:
    """Load a PDF file and convert to Markdown."""
    settings = get_settings()

    # Check if this file should use docling
    if path.name in settings.docling_files:
        return _load_pdf_docling(path)
    else:
        return _load_pdf_pymupdf(path)


def _load_pdf_pymupdf(path: Path) -> tuple[str, int | None]:
    """Load PDF using pymupdf4llm."""
    import pymupdf4llm

    pages = pymupdf4llm.to_markdown(str(path), page_chunks=True)
    if not pages:
        return "", None

    # Build markdown with page markers
    md_parts = []
    for p in pages:
        page_num = p["metadata"]["page_number"]
        md_parts.append(f"<!-- page {page_num} -->\n{p['text']}")

    md = "\n\n".join(md_parts)
    page_count = pages[0]["metadata"]["page_count"]

    return md, page_count


def _load_pdf_docling(path: Path) -> tuple[str, int | None]:
    """Load PDF using docling (for files with broken tables in pymupdf)."""
    # Lazy import to avoid slow startup
    from docling.document_converter import DocumentConverter

    converter = DocumentConverter()
    result = converter.convert(str(path))
    md = result.document.export_to_markdown()
    page_count = len(result.document.pages)

    return md, page_count


def _load_png(path: Path, transcripts: dict[str, dict]) -> tuple[str, int | None]:
    """Load a PNG file by looking up its transcript."""
    # Compute relative path from SOURCES_DIR
    settings = get_settings()
    try:
        rel_path = str(path.relative_to(settings.sources_dir))
    except ValueError:
        # If path is not under sources_dir, use the full path
        rel_path = str(path)

    transcript = transcripts.get(rel_path)
    if transcript is None:
        logger.warning("No transcript found for PNG file: %s", rel_path)
        return "", None

    markdown = transcript.get("markdown", "")
    return markdown, None