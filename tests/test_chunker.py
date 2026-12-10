"""Tests for ecr.ingest.chunker."""

import hashlib
from unittest.mock import patch

import pytest

from ecr.ingest.chunker import chunk_document
from ecr.schemas import DocMeta


@pytest.fixture
def short_meta():
    """Metadata for a short document (FT-IGN-010 style)."""
    return DocMeta(
        doc_id=hashlib.sha1(b"FT-IGN-010.md").hexdigest()[:10],
        path="FT-IGN-010.md",
        file_name="FT-IGN-010.md",
        format="md",
        title="Remplacement des bougies",
    )


@pytest.fixture
def short_markdown():
    """Short markdown with a table (FT-IGN-010 style)."""
    return """# Remplacement des bougies

**Réf.** : FT-IGN-010 | **Révision** : A | **Date** : 19/09/2025 | **Véhicule** : Toutes

Procédure de remplacement des bougies.

| Véhicule | Moteur | Intervalle | Écartement | Couple de serrage |
|----------|--------|------------|------------|-------------------|
| Mistral M26 | ECR-V8T | 5 000 km | 0,80 mm | 25 N·m |
| Sirocco S25 | ECR-V6T | 2 000 km | 0,50 mm | 20 N·m |
| Libeccio L24 | ECR-L4T | 3 000 km | 0,70 mm | 18 N·m |

ATTENTION : moteur chaud, risque de brûlure.
"""


def test_short_doc_whole_doc(short_meta, short_markdown):
    """Short doc with row_keys=False -> exactly 1 parent and 1 whole_doc chunk."""
    with patch("ecr.ingest.chunker.get_settings") as mock_settings:
        mock_settings.return_value.whole_doc_max_tokens = 1000
        mock_settings.return_value.parent_max_chars = 6000
        mock_settings.return_value.row_keys = False
        mock_settings.return_value.index_section_keys = False

        parents, chunks = chunk_document(short_meta, short_markdown, 100)

        assert len(parents) == 1
        assert len(chunks) == 1
        assert chunks[0].kind == "whole_doc"
        assert parents[0].parent_id == chunks[0].parent_id
        assert "[FT-IGN-010.md | Remplacement des bougies]" in chunks[0].text


def test_short_doc_with_row_keys(short_meta, short_markdown):
    """Short doc with row_keys=True -> also 3 table_row chunks."""
    with patch("ecr.ingest.chunker.get_settings") as mock_settings:
        mock_settings.return_value.whole_doc_max_tokens = 1000
        mock_settings.return_value.parent_max_chars = 6000
        mock_settings.return_value.row_keys = True
        mock_settings.return_value.index_section_keys = False

        parents, chunks = chunk_document(short_meta, short_markdown, 100)

        assert len(parents) == 1
        # 1 whole_doc + 3 table_row chunks
        assert len(chunks) == 4

        row_chunks = [c for c in chunks if c.kind == "table_row"]
        assert len(row_chunks) == 3

        # Check Sirocco row
        sirocco_chunk = next(c for c in row_chunks if "Sirocco" in c.text)
        assert "Sirocco S25" in sirocco_chunk.vehicles
        assert "Couple de serrage=20 N·m" in sirocco_chunk.text


def test_long_doc_three_sections():
    """Synthetic 3,000-token doc with 3 '##' sections -> 3 parents."""
    meta = DocMeta(
        doc_id=hashlib.sha1(b"long.md").hexdigest()[:10],
        path="long.md",
        file_name="long.md",
        format="md",
        title="Long document",
    )

    # Create a doc with 3 sections, each long enough to trigger splitting
    markdown = "# Long document\n\n"
    for i in range(3):
        markdown += f"## Section {i + 1}\n\n"
        markdown += "This is a long section. " * 200  # Make it long
        markdown += "\n\n"

    with patch("ecr.ingest.chunker.get_settings") as mock_settings:
        mock_settings.return_value.whole_doc_max_tokens = 1000
        mock_settings.return_value.parent_max_chars = 6000
        mock_settings.return_value.row_keys = False
        mock_settings.return_value.index_section_keys = False

        parents, chunks = chunk_document(meta, markdown, 3000)

        # Should have at least 3 parents (one per section, possibly more if sections are split)
        assert len(parents) >= 3
        assert all(p.kind == "section" for p in chunks)


def test_large_table_not_split_mid_row():
    """A 20,000-character section containing a 40-row table -> no partial rows."""
    meta = DocMeta(
        doc_id=hashlib.sha1(b"table.md").hexdigest()[:10],
        path="table.md",
        file_name="table.md",
        format="md",
        title="Table test",
    )

    # Create a large table
    markdown = "# Table test\n\n"
    markdown += "| Col1 | Col2 | Col3 |\n"
    markdown += "|------|------|------|\n"
    for i in range(40):
        markdown += f"| Row {i} | Value {i} | Data {i} |\n"
    markdown += "\n" + "Padding text. " * 500  # Make section long

    with patch("ecr.ingest.chunker.get_settings") as mock_settings:
        mock_settings.return_value.whole_doc_max_tokens = 1000
        mock_settings.return_value.parent_max_chars = 2000  # Small limit to force splitting
        mock_settings.return_value.row_keys = False
        mock_settings.return_value.index_section_keys = False

        parents, chunks = chunk_document(meta, markdown, 3000)

        # Check that no parent has a partial row
        for parent in parents:
            lines = parent.text.split("\n")
            table_lines = [l for l in lines if l.strip().startswith("|")]
            for line in table_lines:
                # Each table line should be complete (start and end with |)
                assert line.strip().startswith("|")
                assert line.strip().endswith("|")


def test_numbered_list_never_split():
    """A 12-step numbered list is never split."""
    meta = DocMeta(
        doc_id=hashlib.sha1(b"list.md").hexdigest()[:10],
        path="list.md",
        file_name="list.md",
        format="md",
        title="List test",
    )

    # Create a long numbered list
    markdown = "# List test\n\n"
    for i in range(1, 13):
        markdown += f"{i}. Step {i} of the procedure with some extra text to make it longer.\n"
    markdown += "\n" + "Padding. " * 500

    with patch("ecr.ingest.chunker.get_settings") as mock_settings:
        mock_settings.return_value.whole_doc_max_tokens = 1000
        mock_settings.return_value.parent_max_chars = 1000  # Small limit
        mock_settings.return_value.row_keys = False
        mock_settings.return_value.index_section_keys = False

        parents, chunks = chunk_document(meta, markdown, 3000)

        # Find the parent containing the numbered list
        list_parents = [p for p in parents if "1. Step 1" in p.text]
        assert len(list_parents) >= 1

        # The list should be intact in at least one parent
        for parent in list_parents:
            if "1. Step 1" in parent.text:
                # Check all 12 steps are present
                for i in range(1, 13):
                    assert f"{i}. Step {i}" in parent.text
                break