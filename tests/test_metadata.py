"""Tests for ecr.ingest.metadata — minimal, no regex version."""

import hashlib
from pathlib import Path

from ecr.ingest.metadata import extract_metadata


def test_basic_md():
    """Test a simple Markdown file."""
    path = Path("/var/hackaton/sources/bougies_et_allumage.md")
    rel_path = "bougies_et_allumage.md"
    markdown = "# Remplacement des bougies\n\n**Réf.** : FT-IGN-010\n\nContent here."

    meta = extract_metadata(path, rel_path, markdown, {})

    assert meta.doc_id == hashlib.sha1(rel_path.encode()).hexdigest()[:10]
    assert meta.path == rel_path
    assert meta.file_name == "bougies_et_allumage.md"
    assert meta.format == "md"
    assert meta.title == "Remplacement des bougies"
    # All other fields should be defaults
    assert meta.ref is None
    assert meta.revision is None
    assert meta.date is None
    assert meta.vehicles == []
    assert meta.category == "unknown"
    assert meta.doc_type == "unknown"
    assert meta.authority == 2
    assert meta.derived_from is None
    assert meta.language == "fr"
    assert meta.uncertain is False


def test_html_file():
    """Test an HTML file."""
    path = Path("/var/hackaton/sources/fiche_atelier_vidange_V8T.html")
    rel_path = "fiche_atelier_vidange_V8T.html"
    markdown = "# Fiche atelier vidange V8T\n\n**Réf.** : FA-017\n\nContent."

    meta = extract_metadata(path, rel_path, markdown, {})

    assert meta.doc_id == hashlib.sha1(rel_path.encode()).hexdigest()[:10]
    assert meta.path == rel_path
    assert meta.file_name == "fiche_atelier_vidange_V8T.html"
    assert meta.format == "html"
    assert meta.title == "Fiche atelier vidange V8T"
    assert meta.ref is None  # No regex extraction
    assert meta.authority == 2  # Default


def test_pdf_file():
    """Test a PDF file."""
    path = Path("/var/hackaton/sources/CAN_bus_topologie.pdf")
    rel_path = "CAN_bus_topologie.pdf"
    markdown = "<!-- page 1 -->\n# **Topologie du bus CAN — Mistral M26**\n\nContent."

    meta = extract_metadata(path, rel_path, markdown, {})

    assert meta.doc_id == hashlib.sha1(rel_path.encode()).hexdigest()[:10]
    assert meta.path == rel_path
    assert meta.file_name == "CAN_bus_topologie.pdf"
    assert meta.format == "pdf"
    # Title should have bold markers stripped
    assert meta.title == "Topologie du bus CAN — Mistral M26"


def test_no_heading_fallback():
    """Test fallback to file stem when no heading."""
    path = Path("/var/hackaton/sources/no_heading.md")
    rel_path = "no_heading.md"
    markdown = "Just some content without a heading."

    meta = extract_metadata(path, rel_path, markdown, {})

    assert meta.title == "no_heading"  # file stem


def test_overrides():
    """Test that overrides are applied."""
    path = Path("/var/hackaton/sources/test.md")
    rel_path = "test.md"
    markdown = "# Test\n\nContent."
    overrides = {
        "test.md": {
            "ref": "OVERRIDE-001",
            "authority": 4,
        }
    }

    meta = extract_metadata(path, rel_path, markdown, overrides)

    assert meta.ref == "OVERRIDE-001"
    assert meta.authority == 4
    # Other fields should still be set normally
    assert meta.title == "Test"
    assert meta.format == "md"


def test_png_file():
    """Test a PNG file."""
    path = Path("/var/hackaton/sources/diagram.png")
    rel_path = "diagram.png"
    markdown = "# Diagram\n\nTranscribed content."

    meta = extract_metadata(path, rel_path, markdown, {})

    assert meta.format == "png"
    assert meta.title == "Diagram"