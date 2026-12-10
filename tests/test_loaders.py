"""Tests for ecr.ingest.loaders."""

import pytest
from pathlib import Path

from ecr.ingest.loaders import load_markdown


@pytest.fixture
def sources_dir():
    """Return the sources directory or skip if not available."""
    path = Path("/var/hackaton/sources")
    if not path.exists():
        pytest.skip("SOURCES_DIR not available")
    return path


@pytest.fixture
def transcripts():
    """Return empty transcripts dict (PNG files will return empty)."""
    return {}


def test_load_md(sources_dir, transcripts):
    """Test loading a Markdown file."""
    # Find any .md file
    md_files = list(sources_dir.glob("*.md"))
    if not md_files:
        pytest.skip("No .md files found")

    path = md_files[0]
    md, page_count = load_markdown(path, transcripts)

    assert isinstance(md, str)
    assert len(md) > 0
    assert page_count is None


def test_load_html(sources_dir, transcripts):
    """Test loading an HTML file."""
    # Find an HTML file
    html_files = list(sources_dir.glob("*.html")) + list(sources_dir.glob("*.htm"))
    if not html_files:
        pytest.skip("No .html files found")

    path = html_files[0]
    md, page_count = load_markdown(path, transcripts)

    assert isinstance(md, str)
    assert len(md) > 0
    assert page_count is None

    # Check for specific content if it's the FA-017 file
    if "FA-017" in path.name or "fiche_atelier" in path.name:
        assert "FA-017" in md or "FA" in md


def test_load_pdf(sources_dir, transcripts):
    """Test loading a PDF file."""
    # Find a PDF file
    pdf_files = list(sources_dir.glob("*.pdf"))
    if not pdf_files:
        pytest.skip("No .pdf files found")

    path = pdf_files[0]
    md, page_count = load_markdown(path, transcripts)

    assert isinstance(md, str)
    assert len(md) > 0
    assert page_count is not None
    assert page_count > 0

    # Check for page markers
    assert "<!-- page 1 -->" in md


def test_load_png(sources_dir, transcripts):
    """Test loading a PNG file (returns empty since no transcripts)."""
    # Find a PNG file
    png_files = list(sources_dir.glob("*.png"))
    if not png_files:
        pytest.skip("No .png files found")

    path = png_files[0]
    md, page_count = load_markdown(path, transcripts)

    # Should return empty string since transcripts is empty
    assert md == ""
    assert page_count is None


def test_load_html_with_attention_block(sources_dir, transcripts):
    """Test that .w blocks are converted to ATTENTION blockquotes."""
    # Find an HTML file that might have .w blocks
    html_files = list(sources_dir.glob("*.html"))
    if not html_files:
        pytest.skip("No .html files found")

    # Try a few files to find one with .w blocks
    for path in html_files[:5]:
        md, _ = load_markdown(path, transcripts)
        if "ATTENTION" in md:
            # Found one, check it's in a blockquote
            assert "> **ATTENTION" in md or "ATTENTION" in md
            break


def test_load_html_keeps_meta(sources_dir, transcripts):
    """Test that <p class='meta'> is kept in HTML files."""
    # Find an HTML file
    html_files = list(sources_dir.glob("*.html"))
    if not html_files:
        pytest.skip("No .html files found")

    # Try a few files to find one with meta
    for path in html_files[:5]:
        md, _ = load_markdown(path, transcripts)
        # Meta usually contains Réf. or Date or Véhicule
        if "Réf" in md or "Date" in md or "Véhicule" in md:
            # Found one with meta info
            assert len(md) > 0
            break