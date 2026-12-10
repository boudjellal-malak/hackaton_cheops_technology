"""Minimal metadata extraction — no regex, no authority inference.

Only sets doc_id, path, file_name, format and title.
All other DocMeta fields keep their defaults.
The LLM reads the header line (Réf., Révision, Date, Véhicule) from the document text.
"""

import hashlib
import re
from pathlib import Path

from ecr.schemas import DocMeta

# VEHICLES kept here for optional row-key detection (used by detect_vehicle in text_utils)
VEHICLES = {
    "Mistral M26": ["mistral m26", "mistral", "m26", "ecr-v8t", "v8t"],
    "Sirocco S25": ["sirocco s25", "sirocco", "s25", "ecr-v6t", "v6t"],
    "Libeccio L24": ["libeccio l24", "libeccio", "l24", "ecr-l4t", "l4t"],
}

_FORMAT_MAP = {".md": "md", ".html": "html", ".htm": "html", ".pdf": "pdf", ".png": "png"}


def extract_metadata(path: Path, rel_path: str, markdown: str, overrides: dict) -> DocMeta:
    """Extract minimal metadata from a document.

    Only sets doc_id, path, file_name, format and title.
    All other DocMeta fields keep their defaults.
    """
    doc_id = hashlib.sha1(rel_path.encode()).hexdigest()[:10]
    file_name = path.name
    suffix = path.suffix.lower()
    fmt = _FORMAT_MAP.get(suffix, "md")

    # Title: first "# " heading, else file stem
    title = ""
    for line in markdown.split("\n"):
        stripped = line.strip()
        if stripped.startswith("# "):
            title = stripped[2:].strip()
            # Remove markdown bold/italic markers
            title = re.sub(r"\*{1,2}", "", title).strip()
            break
    if not title:
        title = path.stem

    meta = DocMeta(
        doc_id=doc_id,
        path=rel_path,
        file_name=file_name,
        format=fmt,
        title=title,
    )

    # Apply overrides on top
    if rel_path in overrides:
        meta = meta.model_copy(update=overrides[rel_path])

    return meta