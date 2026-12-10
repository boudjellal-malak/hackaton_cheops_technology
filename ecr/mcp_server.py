"""MCP server exposing search_docs and get_document tools."""

import asyncio
import json
import logging

from mcp.server.fastmcp import FastMCP
from starlette.requests import Request
from starlette.responses import JSONResponse

from ecr.config import get_settings
from ecr.retrieval.index_store import get_store
from ecr.retrieval.search import search

logger = logging.getLogger(__name__)

mcp = FastMCP(
    "ecr-docs",
    instructions="Recherche dans la documentation technique de l'écurie ECR.",
    host="0.0.0.0",
    port=8001,
)


@mcp.tool()
def search_docs(query: str) -> str:
    """Cherche dans la documentation ECR. query = requête courte en français avec la voiture (nom + code, ex. "Sirocco S25"), la pièce ou le système et ce qui est demandé ; recopie telles quelles les références (ex. FT-IGN-010) et numéros de pièce. Renvoie des passages avec un id à citer sous la forme [S:id]."""
    return search(query).model_dump_json()


@mcp.tool()
def get_document(doc_ref: str) -> str:
    """Renvoie le texte complet d'un document par son doc_id, nom de fichier (avec ou sans extension) ou titre."""
    store = get_store()

    # Look up by doc_id
    if doc_ref in store.docs:
        doc = store.docs[doc_ref]
    else:
        # Look up by file_name (with or without extension)
        doc = None
        for d in store.docs.values():
            if d.file_name == doc_ref or d.file_name.rsplit(".", 1)[0] == doc_ref:
                doc = d
                break

        # Look up by title (case-insensitive)
        if doc is None:
            doc_lower = doc_ref.lower()
            for d in store.docs.values():
                if d.title.lower() == doc_lower:
                    doc = d
                    break

    if doc is None:
        return json.dumps({"found": False})

    # Collect all parents for this doc
    doc_parents = [p for p in store.parents.values() if p.doc_id == doc.doc_id]
    if not doc_parents:
        return json.dumps({"found": False})

    # Build full text
    header = f"[{doc.file_name} | {doc.title}]"
    text = header + "\n" + "\n\n".join(p.text for p in doc_parents)

    return json.dumps({
        "found": True,
        "doc_id": doc.doc_id,
        "file_name": doc.file_name,
        "title": doc.title,
        "text": text,
    }, ensure_ascii=False)


@mcp.custom_route("/admin/rebuild", methods=["POST"])
async def rebuild(request: Request) -> JSONResponse:
    """Rebuild the search index. Requires X-Admin-Token header."""
    settings = get_settings()
    token = request.headers.get("X-Admin-Token", "")

    if token != settings.admin_token:
        return JSONResponse({"error": "Unauthorized"}, status_code=401)

    from ecr.ingest.build_index import build_index
    manifest = await asyncio.to_thread(build_index)
    return JSONResponse(manifest)


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)

    # Warm up index and embedder
    logger.info("Warming up index and embedder...")
    get_store()
    search("test warmup")
    logger.info("Warm-up complete. Starting MCP server on port 8001...")

    mcp.run(transport="streamable-http")