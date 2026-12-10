"""Hybrid search: BM25 + dense → RRF → dedupe → gate."""

import time

import numpy as np

from ecr.config import get_settings
from ecr.retrieval.index_store import get_store
from ecr.retrieval.models import get_embedder
from ecr.schemas import Passage, SearchResult
from ecr.text_utils import extract_refs, tokenize


def search(query: str) -> SearchResult:
    """Search the index.

    Args:
        query: Search query (no metadata filters).

    Returns:
        SearchResult with passages or found=False.
    """
    settings = get_settings()
    store = get_store()
    embedder = get_embedder()

    start_time = time.time()

    # 1. Dense search
    q = embedder.encode([query], normalize_embeddings=True)[0]
    dense_scores = store.dense @ q
    dense_top_k = min(settings.dense_k, len(dense_scores))
    dense_indices = np.argsort(dense_scores)[-dense_top_k:][::-1]

    # 2. BM25 search
    query_tokens = tokenize(query)
    bm25_scores = store.bm25.get_scores(query_tokens)
    bm25_top_k = min(settings.bm25_k, len(bm25_scores))
    bm25_indices = np.argsort(bm25_scores)[-bm25_top_k:][::-1]

    # Add +5 BM25 score to chunks whose text contains any extract_refs(query) exactly
    query_refs = extract_refs(query)
    if query_refs:
        for idx in bm25_indices:
            chunk = store.chunks[idx]
            if any(ref in chunk.text for ref in query_refs):
                bm25_scores[idx] += 5

    # 3. RRF (Reciprocal Rank Fusion)
    rrf_scores = {}
    chunk_to_parent = {}

    # Dense rankings
    for rank, idx in enumerate(dense_indices, 1):
        chunk = store.chunks[idx]
        rrf_scores[idx] = rrf_scores.get(idx, 0) + 1 / (settings.rrf_k + rank)
        chunk_to_parent[idx] = chunk.parent_id

    # BM25 rankings
    for rank, idx in enumerate(bm25_indices, 1):
        chunk = store.chunks[idx]
        rrf_scores[idx] = rrf_scores.get(idx, 0) + 1 / (settings.rrf_k + rank)
        chunk_to_parent[idx] = chunk.parent_id

    # 4. Dedupe by parent_id, keeping best RRF
    parent_scores = {}
    parent_dense_cosine = {}

    for idx, rrf_score in rrf_scores.items():
        parent_id = chunk_to_parent[idx]
        if parent_id not in parent_scores or rrf_score > parent_scores[parent_id]:
            parent_scores[parent_id] = rrf_score
            parent_dense_cosine[parent_id] = dense_scores[idx]

    # 5. Rerank (if enabled) or use RRF order
    if settings.rerank_enabled:
        # Take top rerank_candidates parents
        sorted_parents = sorted(parent_scores.items(), key=lambda x: x[1], reverse=True)
        top_parents = sorted_parents[:settings.rerank_candidates]

        # Rerank
        from ecr.retrieval.models import get_reranker
        reranker = get_reranker()

        pairs = []
        parent_ids = []
        for parent_id, _ in top_parents:
            parent = store.parents[parent_id]
            pairs.append((query, parent.text[:2000]))
            parent_ids.append(parent_id)

        rerank_scores = reranker.predict(pairs)

        # Apply sigmoid if scores are outside 0..1
        if rerank_scores.min() < 0 or rerank_scores.max() > 1:
            rerank_scores = 1 / (1 + np.exp(-rerank_scores))

        # Update scores
        for parent_id, score in zip(parent_ids, rerank_scores):
            parent_scores[parent_id] = score
    else:
        # Use RRF order for ranking, but use dense cosine for scoring/gating
        sorted_parents = sorted(parent_scores.items(), key=lambda x: x[1], reverse=True)

    # 6. Keep top final_k
    top_parents = sorted_parents[:settings.final_k]

    # 7. Gate (no threshold — always return results if any exist)
    if not top_parents:
        return SearchResult(found=False, reason="aucun passage suffisamment pertinent")

    # 8. Build Passage objects (score = dense cosine, not RRF)
    passages = []
    for parent_id, _rrf_score in top_parents:
        parent = store.parents[parent_id]
        doc = store.docs[parent.doc_id]
        dense_score = parent_dense_cosine.get(parent_id, 0.0)

        passage = Passage(
            id=parent_id,
            doc_id=parent.doc_id,
            ref=doc.ref,
            title=doc.title,
            file=doc.file_name,
            doc_type=doc.doc_type,
            authority=doc.authority,
            revision=doc.revision,
            date=doc.date,
            vehicles=doc.vehicles,
            warning=None,  # No warnings in minimal metadata mode
            score=float(dense_score),
            text=parent.text,
        )
        passages.append(passage)

    elapsed_ms = (time.time() - start_time) * 1000
    logger.info("Search '%s' took %.2f ms", query[:50], elapsed_ms)

    return SearchResult(found=True, passages=passages)


# Import logger at the end to avoid circular imports
import logging
logger = logging.getLogger(__name__)