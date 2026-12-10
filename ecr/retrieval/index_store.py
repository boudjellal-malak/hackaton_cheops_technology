"""Index store for loading and caching the search index."""

import json
import pickle
from functools import lru_cache
from pathlib import Path

import numpy as np
from rank_bm25 import BM25Okapi

from ecr.config import get_settings
from ecr.schemas import Chunk, DocMeta, Parent


class IndexStore:
    """In-memory store for the search index."""

    def __init__(self):
        self.docs: dict[str, DocMeta] = {}
        self.parents: dict[str, Parent] = {}
        self.chunks: list[Chunk] = []
        self.dense: np.ndarray = np.array([])
        self.bm25: BM25Okapi | None = None
        self.manifest: dict = {}

    @classmethod
    def load(cls, index_dir: Path) -> "IndexStore":
        """Load the index from disk."""
        store = cls()

        # Load docs.jsonl
        docs_path = index_dir / "docs.jsonl"
        if docs_path.exists():
            with open(docs_path) as f:
                for line in f:
                    doc_dict = json.loads(line)
                    doc = DocMeta(**doc_dict)
                    store.docs[doc.doc_id] = doc

        # Load parents.jsonl
        parents_path = index_dir / "parents.jsonl"
        if parents_path.exists():
            with open(parents_path) as f:
                for line in f:
                    parent_dict = json.loads(line)
                    parent = Parent(**parent_dict)
                    store.parents[parent.parent_id] = parent

        # Load chunks.jsonl
        chunks_path = index_dir / "chunks.jsonl"
        if chunks_path.exists():
            with open(chunks_path) as f:
                for line in f:
                    chunk_dict = json.loads(line)
                    chunk = Chunk(**chunk_dict)
                    store.chunks.append(chunk)

        # Load dense.npy
        dense_path = index_dir / "dense.npy"
        if dense_path.exists():
            store.dense = np.load(dense_path)

        # Load bm25.pkl
        bm25_path = index_dir / "bm25.pkl"
        if bm25_path.exists():
            with open(bm25_path, "rb") as f:
                store.bm25 = pickle.load(f)

        # Load manifest.json
        manifest_path = index_dir / "manifest.json"
        if manifest_path.exists():
            with open(manifest_path) as f:
                store.manifest = json.load(f)

        return store


@lru_cache
def get_store() -> IndexStore:
    """Get cached index store, reloading if manifest changed."""
    settings = get_settings()
    index_dir = settings.index_dir

    if not index_dir.exists():
        raise FileNotFoundError(
            f"Index directory does not exist: {index_dir}. "
            "Run 'python -m ecr.ingest.build_index' first."
        )

    # Check if manifest changed (simple cache invalidation)
    manifest_path = index_dir / "manifest.json"
    if manifest_path.exists():
        manifest_mtime = manifest_path.stat().st_mtime
        cache_key = f"{index_dir}:{manifest_mtime}"

        # Clear cache if manifest changed
        if hasattr(get_store, "_cache_key") and get_store._cache_key != cache_key:
            get_store.cache_clear()

        get_store._cache_key = cache_key

    return IndexStore.load(index_dir)