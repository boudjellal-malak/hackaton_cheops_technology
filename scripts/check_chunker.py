#!/usr/bin/env python3
"""Throwaway script to check chunking on all corpus files.

Loads the bge-m3 tokenizer, runs load_markdown -> extract_metadata -> token count -> chunk_document
for every file in SOURCES_DIR. Writes data/index/doc_lengths.csv and prints statistics.
"""

import csv
import sys
from pathlib import Path
from collections import defaultdict
from statistics import median

# Add project root to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from transformers import AutoTokenizer
from ecr.config import get_settings
from ecr.ingest.loaders import load_markdown
from ecr.ingest.metadata import extract_metadata
from ecr.ingest.chunker import chunk_document


def main():
    settings = get_settings()
    sources_dir = settings.sources_dir

    if not sources_dir.exists():
        print(f"ERROR: SOURCES_DIR does not exist: {sources_dir}")
        sys.exit(1)

    # Load transcripts for PNG files
    transcripts_path = settings.data_dir / "image_transcripts.json"
    transcripts = {}
    if transcripts_path.exists():
        import json
        transcripts = json.loads(transcripts_path.read_text())
        print(f"✓ Loaded {len(transcripts)} image transcripts\n")

    # Load tokenizer only (not the full model)
    print(f"Loading tokenizer: {settings.embed_model}...")
    tokenizer = AutoTokenizer.from_pretrained(settings.embed_model)
    print("✓ Tokenizer loaded\n")

    # Collect all files
    all_files = sorted([f for f in sources_dir.rglob("*") if f.is_file()])
    print(f"Processing {len(all_files)} files...\n")

    # Track stats
    format_tokens = defaultdict(list)
    format_parents = defaultdict(int)
    format_chunks = defaultdict(int)
    over_threshold = []
    rows = []

    for path in all_files:
        rel_path = str(path.relative_to(sources_dir))
        suffix = path.suffix.lower()

        try:
            # Load markdown (with transcripts for PNG files)
            md, _ = load_markdown(path, transcripts)

            # Extract metadata
            meta = extract_metadata(path, rel_path, md, {})

            # Count tokens
            tokens = tokenizer.encode(md, add_special_tokens=False)
            n_tokens = len(tokens)

            # Chunk document
            parents, chunks = chunk_document(meta, md, n_tokens)

            # Record stats
            format_tokens[suffix].append(n_tokens)
            format_parents[suffix] += len(parents)
            format_chunks[suffix] += len(chunks)

            # Check if over threshold
            if n_tokens > settings.whole_doc_max_tokens:
                over_threshold.append((rel_path, suffix, n_tokens))

            # Add to CSV rows
            rows.append({
                "path": rel_path,
                "format": suffix,
                "n_tokens": n_tokens,
                "n_parents": len(parents),
                "n_chunks": len(chunks),
            })

        except Exception as e:
            print(f"ERROR processing {rel_path}: {e}")

    # Write CSV
    output_dir = settings.data_dir / "index"
    output_dir.mkdir(parents=True, exist_ok=True)
    csv_path = output_dir / "doc_lengths.csv"

    with open(csv_path, "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=["path", "format", "n_tokens", "n_parents", "n_chunks"])
        writer.writeheader()
        writer.writerows(rows)

    print(f"✓ Written {csv_path}\n")

    # Print statistics
    print("=" * 80)
    print("TOKEN STATISTICS PER FORMAT")
    print("=" * 80)
    for fmt in sorted(format_tokens.keys()):
        tokens = format_tokens[fmt]
        if not tokens:
            continue
        print(f"\n{fmt} ({len(tokens)} files):")
        print(f"  Min:    {min(tokens):,} tokens")
        print(f"  Median: {median(tokens):,.0f} tokens")
        print(f"  Max:    {max(tokens):,} tokens")
        print(f"  Parents: {format_parents[fmt]}")
        print(f"  Chunks:  {format_chunks[fmt]}")

    print("\n" + "=" * 80)
    print(f"DOCUMENTS OVER {settings.whole_doc_max_tokens} TOKENS ({len(over_threshold)}):")
    print("=" * 80)
    if over_threshold:
        for rel_path, fmt, n_tokens in over_threshold:
            print(f"  {rel_path} ({fmt}): {n_tokens:,} tokens")
    else:
        print("  None")

    print("\n" + "=" * 80)
    print("TOTALS")
    print("=" * 80)
    total_parents = sum(format_parents.values())
    total_chunks = sum(format_chunks.values())
    print(f"  Total parents: {total_parents}")
    print(f"  Total chunks:  {total_chunks}")


if __name__ == "__main__":
    main()