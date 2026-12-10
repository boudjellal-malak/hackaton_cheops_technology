"""Cached model loaders for embeddings and reranking."""

from functools import lru_cache

import torch
from sentence_transformers import SentenceTransformer, CrossEncoder

from ecr.config import get_settings

# Set torch threads once at module level (2 CPU cores on this VM)
torch.set_num_threads(2)


@lru_cache
def get_embedder() -> SentenceTransformer:
    """Get cached embedder model."""
    settings = get_settings()
    model = SentenceTransformer(settings.embed_model, device=settings.device)
    # Set max sequence length to 1024 (all docs are under 1000 tokens)
    model.max_seq_length = 1024
    return model


@lru_cache
def get_reranker() -> CrossEncoder:
    """Get cached reranker model."""
    settings = get_settings()
    return CrossEncoder(
        settings.rerank_model,
        device=settings.device,
        max_length=settings.rerank_max_length,
    )