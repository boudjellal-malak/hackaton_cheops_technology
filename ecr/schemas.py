from typing import Literal
from pydantic import BaseModel, Field

DocType = Literal["official", "supplier", "derived_copy", "report", "informal_note", "unknown"]
ChunkKind = Literal["section", "table_row", "procedure", "image", "whole_doc"]

class DocMeta(BaseModel):
    doc_id: str                    # sha1(relative path)[:10]
    path: str                      # relative to SOURCES_DIR
    file_name: str
    format: Literal["md", "html", "pdf", "png"]
    title: str
    ref: str | None = None         # e.g. "FT-IGN-010", "BROUILLON"
    revision: str | None = None    # e.g. "A"
    date: str | None = None        # ISO "2025-09-19"
    vehicles: list[str] = Field(default_factory=list)  # canonical names; ["ALL"] for "Toutes"
    category: str = "unknown"
    doc_type: DocType = "unknown"
    authority: int = 2             # 4 official .. 1 informal note
    derived_from: str | None = None  # ref of parent doc, e.g. "PRO-M26-OIL-01"
    language: Literal["fr", "en"] = "fr"
    uncertain: bool = False        # contains "??", "à confirmer", "non validé"

class Parent(BaseModel):
    parent_id: str                 # sha1(doc_id + heading_path)[:8], used in citations [S:xxxxxxxx]
    doc_id: str
    heading_path: list[str]
    text: str                      # Markdown, <= parent_max_chars
    page: int | None = None

class Chunk(BaseModel):
    chunk_id: str
    parent_id: str
    doc_id: str
    kind: ChunkKind
    header: str                    # contextual header line
    text: str                      # chunk body (indexed as header + "\n" + text)
    vehicles: list[str] = Field(default_factory=list)

class Passage(BaseModel):          # what search_docs returns per hit
    id: str                        # = parent_id
    doc_id: str
    ref: str | None
    title: str
    file: str
    doc_type: DocType
    authority: int
    revision: str | None
    date: str | None
    vehicles: list[str]
    warning: str | None            # e.g. "Brouillon non validé" or "Valeur lue sur un graphique"
    score: float                   # reranker score 0..1
    text: str

class SearchResult(BaseModel):
    found: bool
    reason: str | None = None      # why found=False
    passages: list[Passage] = Field(default_factory=list)

class Citation(BaseModel):
    id: str
    doc_ref: str | None
    title: str
    file: str
    url: str                       # /api/files/{doc_id}
    excerpt: str
    is_image: bool

class ChatRequest(BaseModel):
    message: str
    thread_id: str
    vehicle: str | None = None
    category: str | None = None

class ChatResponse(BaseModel):
    answer: str
    citations: list[Citation]
    confidence: Literal["high", "medium", "low"]
    abstained: bool