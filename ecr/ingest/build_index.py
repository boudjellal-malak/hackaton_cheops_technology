"""Build the search index from all source documents."""

import json
import logging
import os
import pickle
import shutil
import tempfile
import time
from collections import defaultdict
from pathlib import Path

import numpy as np
import yaml
from rank_bm25 import BM25Okapi

from ecr.config import get_settings
from ecr.ingest.chunker import chunk_document
from ecr.ingest.loaders import load_markdown
from ecr.ingest.metadata import extract_metadata
from ecr.retrieval.models import get_embedder
from ecr.text_utils import tokenize

logger = logging.getLogger(__name__)


def build_index() -> dict:
    """Build the search index.

    Returns:
        Manifest dict with build statistics.
    """
    settings = get_settings()
    sources_dir = settings.sources_dir
    index_dir = settings.index_dir

    if not sources_dir.exists():
        raise FileNotFoundError(f"SOURCES_DIR does not exist: {sources_dir}")

    # Load transcripts and overrides
    transcripts_path = settings.data_dir / "image_transcripts.json"
    transcripts = {}
    if transcripts_path.exists():
        transcripts = json.loads(transcripts_path.read_text())
        logger.info("Loaded %d image transcripts", len(transcripts))

    overrides_path = settings.data_dir / "metadata_overrides.yaml"
    overrides = {}
    if overrides_path.exists():
        overrides = yaml.safe_load(overrides_path.read_text()) or {}
        logger.info("Loaded %d metadata overrides", len(overrides))

    # Find all source files
    all_files = sorted([
        f for f in sources_dir.rglob("*")
        if f.is_file() and f.suffix.lower() in {".md", ".html", ".htm", ".pdf", ".png"}
    ])
    logger.info("Found %d source files", len(all_files))

    # Process each file
    docs = {}
    parents = {}
    chunks = []
    texts = []
    files_failed = []
    format_counts = defaultdict(int)
    doc_lengths = []

    start_time = time.time()

    for path in all_files:
        rel_path = str(path.relative_to(sources_dir))
        suffix = path.suffix.lower()

        try:
            # Load markdown
            markdown, _ = load_markdown(path, transcripts)

            # Extract metadata
            meta = extract_metadata(path, rel_path, markdown, overrides)

            # Count tokens
            embedder = get_embedder()
            n_tokens = len(embedder.tokenizer(markdown)["input_ids"])

            # Chunk document
            doc_parents, doc_chunks = chunk_document(meta, markdown, n_tokens)

            # Store
            docs[meta.doc_id] = meta.model_dump()
            for parent in doc_parents:
                parents[parent.parent_id] = parent.model_dump()
            chunks.extend([c.model_dump() for c in doc_chunks])

            # Collect texts for indexing
            for chunk in doc_chunks:
                texts.append(chunk.header + "\n" + chunk.text)

            # Record doc length
            doc_lengths.append({
                "path": rel_path,
                "format": suffix,
                "n_tokens": n_tokens,
                "n_parents": len(doc_parents),
                "n_chunks": len(doc_chunks),
            })

            format_counts[suffix] += 1

        except Exception as e:
            logger.error("Failed to process %s: %s", rel_path, e)
            files_failed.append(rel_path)

    elapsed = time.time() - start_time
    logger.info("Processed %d files in %.2f seconds", len(all_files), elapsed)

    # Encode dense vectors
    logger.info("Encoding dense vectors...")
    embedder = get_embedder()
    dense = embedder.encode(
        texts,
        batch_size=16,
        normalize_embeddings=True,
        show_progress_bar=True,
    ).astype(np.float32)

    # Build BM25 index
    logger.info("Building BM25 index...")
    tokenized_texts = [tokenize(t) for t in texts]
    bm25 = BM25Okapi(tokenized_texts)

    # Write to temp dir then atomically rename
    logger.info("Writing index to disk...")
    temp_dir = Path(tempfile.mkdtemp(dir=index_dir.parent))

    try:
        # Write docs.jsonl
        with open(temp_dir / "docs.jsonl", "w") as f:
            for doc_id, doc in docs.items():
                f.write(json.dumps(doc, ensure_ascii=False) + "\n")

        # Write parents.jsonl
        with open(temp_dir / "parents.jsonl", "w") as f:
            for parent_id, parent in parents.items():
                f.write(json.dumps(parent, ensure_ascii=False) + "\n")

        # Write chunks.jsonl
        with open(temp_dir / "chunks.jsonl", "w") as f:
            for chunk in chunks:
                f.write(json.dumps(chunk, ensure_ascii=False) + "\n")

        # Write dense.npy
        np.save(temp_dir / "dense.npy", dense)

        # Write bm25.pkl
        with open(temp_dir / "bm25.pkl", "wb") as f:
            pickle.dump(bm25, f)

        # Write doc_lengths.csv
        import csv
        with open(temp_dir / "doc_lengths.csv", "w", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=["path", "format", "n_tokens", "n_parents", "n_chunks"])
            writer.writeheader()
            writer.writerows(doc_lengths)

        # Write manifest.json
        manifest = {
            "built_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
            "n_docs": len(docs),
            "n_parents": len(parents),
            "n_chunks": len(chunks),
            "embed_model": settings.embed_model,
            "files_failed": files_failed,
            "format_counts": dict(format_counts),
            "build_time_seconds": elapsed,
        }
        with open(temp_dir / "manifest.json", "w") as f:
            json.dump(manifest, f, indent=2)

        # Atomically rename
        if index_dir.exists():
            shutil.rmtree(index_dir)
        temp_dir.rename(index_dir)

        logger.info("Index built successfully")
        return manifest

    except Exception:
        # Clean up temp dir on error
        shutil.rmtree(temp_dir, ignore_errors=True)
        raise


if __name__ == "__main__":
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    )

    start = time.time()
    manifest = build_index()
    elapsed = time.time() - start

    print(f"\n{'=' * 80}")
    print("INDEX BUILD COMPLETE")
    print(f"{'=' * 80}")
    print(f"Total time: {elapsed:.2f} seconds")
    print(f"Documents: {manifest['n_docs']}")
    print(f"Parents: {manifest['n_parents']}")
    print(f"Chunks: {manifest['n_chunks']}")
    print(f"Failed: {len(manifest['files_failed'])}")
    print(f"\nFormat counts:")
    for fmt, count in sorted(manifest['format_counts'].items()):
        print(f"  {fmt}: {count}")
    print(f"{'=' * 80}\n")