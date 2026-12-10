"""FastAPI application for the ECR RAG assistant."""

import json
import logging
import re
from contextlib import asynccontextmanager, AsyncExitStack
from pathlib import Path

import httpx
from fastapi import FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, JSONResponse
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.checkpoint.postgres.aio import AsyncPostgresSaver

from ecr.config import get_settings
from ecr.schemas import ChatRequest, ChatResponse, Citation
from ecr.agent.graph import build_agent
from ecr.agent.guard import citation_guard, collect_turn_passages, count_corrections, _text, CITE_RE

logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Initialize agent and memory on startup."""
    s = get_settings()
    async with AsyncExitStack() as stack:
        saver = InMemorySaver()
        if s.postgres_dsn:
            try:
                saver = await stack.enter_async_context(
                    AsyncPostgresSaver.from_conn_string(s.postgres_dsn)
                )
                await saver.setup()  # Creates ONLY checkpoint tables, idempotent
                logger.info("Connected to Postgres for conversation memory")
            except Exception as e:
                logger.warning("Postgres unavailable, using InMemorySaver: %s", e)
                saver = InMemorySaver()
        
        app.state.memory = "postgres" if not isinstance(saver, InMemorySaver) else "memory"
        app.state.agent = await build_agent(s, saver)
        app.state.settings = s
        logger.info("Agent ready (memory: %s)", app.state.memory)
        yield


app = FastAPI(title="ECR RAG API", lifespan=lifespan)

# CORS allow all (demo)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/health")
async def health():
    """Health check endpoint."""
    settings = app.state.settings
    index_dir = settings.index_dir
    manifest_path = index_dir / "manifest.json"
    
    if manifest_path.exists():
        manifest = json.loads(manifest_path.read_text())
    else:
        manifest = {"n_docs": 0, "n_parents": 0, "n_chunks": 0}
    
    return {
        "status": "ok",
        "memory": app.state.memory,
        "llm": settings.llm_model,
        **manifest,
    }


@app.post("/chat", response_model=ChatResponse)
async def chat(req: ChatRequest):
    """Main chat endpoint."""
    try:
        result = await app.state.agent.ainvoke(
            {"messages": [{"role": "user", "content": req.message}]},
            config={"configurable": {"thread_id": req.thread_id}},
        )
        
        msgs = result["messages"]
        answer = _text(msgs[-1].content)
        
        # Log search queries and guard corrections
        search_queries = []
        for msg in msgs:
            if hasattr(msg, "tool_calls") and msg.tool_calls:
                for tc in msg.tool_calls:
                    if tc["name"] == "search_docs":
                        search_queries.append(tc["args"].get("query", ""))
        
        corrections = count_corrections(msgs)
        logger.info(
            "Chat thread=%s queries=%s corrections=%d",
            req.thread_id, search_queries, corrections
        )
        
        # Build citations
        passages = collect_turn_passages(msgs)
        cited_ids = []
        for match in CITE_RE.finditer(answer):
            cid = match.group(1)
            if cid in passages and cid not in cited_ids:
                cited_ids.append(cid)
        
        citations = []
        for cid in cited_ids:
            p = passages[cid]
            # doc_ref = ref or file name without extension
            doc_ref = p.get("ref") or p.get("file", "").rsplit(".", 1)[0]
            file_name = p.get("file", "")
            text = p.get("text", "")
            
            # Excerpt: first 300 chars after header line
            lines = text.split("\n")
            excerpt_lines = []
            for line in lines[1:]:  # Skip header line
                excerpt_lines.append(line)
                if len("\n".join(excerpt_lines)) > 300:
                    break
            excerpt = "\n".join(excerpt_lines)[:300]
            
            citations.append(Citation(
                id=cid,
                doc_ref=doc_ref,
                title=p.get("title", ""),
                file=file_name,
                url=f"/api/files/{p.get('doc_id', '')}",
                excerpt=excerpt,
                is_image=file_name.endswith(".png"),
            ))
        
        # Determine abstention and confidence
        # Only mark as abstained if the answer explicitly says "je ne sais pas"
        # Greetings and clarifying questions without citations are not abstentions
        abstained = answer.lower().startswith("je ne sais pas")
        
        if abstained:
            confidence = "low"
        elif corrections == 0:
            confidence = "high"
        else:
            confidence = "medium"
        
        return ChatResponse(
            answer=answer,
            citations=citations,
            confidence=confidence,
            abstained=abstained,
        )
        
    except Exception as e:
        logger.error("Chat error: %s", e)
        raise HTTPException(status_code=503, detail="LLM indisponible")


@app.post("/ingest")
async def ingest(request: Request):
    """Rebuild the search index (forwards to MCP server)."""
    settings = app.state.settings
    token = request.headers.get("X-Admin-Token", "")
    
    if token != settings.admin_token:
        raise HTTPException(status_code=401, detail="Unauthorized")
    
    # Forward to MCP server's /admin/rebuild
    mcp_base = settings.mcp_url.rsplit("/mcp", 1)[0]
    rebuild_url = f"{mcp_base}/admin/rebuild"
    
    try:
        async with httpx.AsyncClient(timeout=600) as client:
            resp = await client.post(rebuild_url, headers={"X-Admin-Token": token})
            if resp.status_code == 200:
                return JSONResponse(resp.json())
            else:
                raise HTTPException(status_code=resp.status_code, detail=resp.text)
    except Exception as e:
        logger.error("Ingest error: %s", e)
        raise HTTPException(status_code=503, detail="Rebuild failed")


@app.get("/files/{doc_id}")
async def get_file(doc_id: str):
    """Serve a source file by doc_id."""
    settings = app.state.settings
    docs_path = settings.index_dir / "docs.jsonl"
    
    if not docs_path.exists():
        raise HTTPException(status_code=404, detail="Index not built")
    
    # Look up doc_id in docs.jsonl
    doc_meta = None
    with open(docs_path) as f:
        for line in f:
            doc = json.loads(line)
            if doc.get("doc_id") == doc_id:
                doc_meta = doc
                break
    
    if not doc_meta:
        raise HTTPException(status_code=404, detail="Document not found")
    
    file_path = settings.sources_dir / doc_meta["path"]
    if not file_path.exists():
        raise HTTPException(status_code=404, detail="File not found")
    
    # Determine media type
    suffix = file_path.suffix.lower()
    media_types = {
        ".png": "image/png",
        ".jpg": "image/jpeg",
        ".jpeg": "image/jpeg",
        ".gif": "image/gif",
        ".pdf": "application/pdf",
        ".md": "text/markdown",
        ".html": "text/html",
        ".htm": "text/html",
    }
    media_type = media_types.get(suffix, "text/plain")
    
    return FileResponse(file_path, media_type=media_type)


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)