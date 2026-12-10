"""Transcribe PNG images using Qwen vision model.

For every *.png under SOURCES_DIR, sends the image to Qwen and writes
data/image_transcripts.json with the transcription.

Skips files whose sha256 already matches (cache).
"""

import base64
import hashlib
import json
import logging
import re
import sys
from pathlib import Path

from openai import OpenAI

from ecr.config import get_settings

logger = logging.getLogger(__name__)

PROMPT = """Transcris fidèlement cette image d'un document technique. Commence par une ligne 'TYPE: table|diagram|graph|text'. Puis: un titre '# ...'; si l'image montre Réf./Révision/Date/Véhicule, recopie-les sur des lignes '**Réf. :** ...'. Tableau -> tableau Markdown exact avec unités. Schéma -> liste des éléments étiquetés et de leurs liaisons, sans rien déduire. Graphique -> titre, axes et unités, séries, et seulement les valeurs lisibles, chacune suivie de '(≈ lu sur le graphique)'. N'invente rien; écris [illisible] si nécessaire."""


def transcribe_images() -> dict[str, dict]:
    """Transcribe all PNG images in SOURCES_DIR.

    Returns:
        Dict mapping relative paths to transcript dicts.
    """
    settings = get_settings()
    sources_dir = settings.sources_dir
    output_path = settings.data_dir / "image_transcripts.json"

    if not sources_dir.exists():
        logger.error("SOURCES_DIR does not exist: %s", sources_dir)
        return {}

    # Load existing transcripts (cache)
    existing = {}
    if output_path.exists():
        try:
            existing = json.loads(output_path.read_text())
            logger.info("Loaded %d existing transcripts", len(existing))
        except Exception as e:
            logger.warning("Could not load existing transcripts: %s", e)

    # Find all PNG files
    png_files = sorted(sources_dir.rglob("*.png"))
    logger.info("Found %d PNG files", len(png_files))

    # Initialize OpenAI client
    client = OpenAI(
        base_url=settings.llm_base_url,
        api_key=settings.llm_api_key,
        timeout=180.0,
    )

    transcripts = {}
    processed = 0
    skipped = 0
    errors = 0

    for path in png_files:
        rel_path = str(path.relative_to(sources_dir))

        # Compute sha256
        sha256 = hashlib.sha256(path.read_bytes()).hexdigest()

        # Check cache
        if rel_path in existing and existing[rel_path].get("sha256") == sha256:
            logger.info("Skipping %s (cached)", rel_path)
            transcripts[rel_path] = existing[rel_path]
            skipped += 1
            continue

        # Transcribe
        logger.info("Transcribing %s...", rel_path)
        try:
            transcript = _transcribe_single(client, path, settings, sha256)
            transcripts[rel_path] = transcript
            processed += 1
            logger.info("✓ Transcribed %s (kind: %s)", rel_path, transcript.get("kind", "unknown"))
        except Exception as e:
            logger.error("✗ Error transcribing %s: %s", rel_path, e)
            errors += 1
            # Keep existing transcript if available
            if rel_path in existing:
                transcripts[rel_path] = existing[rel_path]

    # Write output
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(json.dumps(transcripts, indent=2, ensure_ascii=False))
    logger.info("Wrote %d transcripts to %s", len(transcripts), output_path)

    # Print summary
    print(f"\n{'=' * 80}")
    print(f"TRANSCRIPTION SUMMARY")
    print(f"{'=' * 80}")
    print(f"Total PNG files: {len(png_files)}")
    print(f"Processed: {processed}")
    print(f"Skipped (cached): {skipped}")
    print(f"Errors: {errors}")
    print(f"{'=' * 80}\n")

    return transcripts


def _transcribe_single(client: OpenAI, path: Path, settings, sha256: str) -> dict:
    """Transcribe a single PNG image."""
    # Encode image
    b64 = base64.b64encode(path.read_bytes()).decode()

    # Call API with retry
    for attempt in range(2):
        try:
            resp = client.chat.completions.create(
                model=settings.llm_model,
                temperature=0,
                max_tokens=4000,
                messages=[{
                    "role": "user",
                    "content": [
                        {"type": "text", "text": PROMPT},
                        {"type": "image_url", "image_url": {"url": f"data:image/png;base64,{b64}"}},
                    ],
                }],
                extra_body={"chat_template_kwargs": {"enable_thinking": False}},
            )

            markdown = resp.choices[0].message.content

            # Parse TYPE line
            kind = "text"
            lines = markdown.split("\n")
            if lines and lines[0].strip().startswith("TYPE:"):
                kind_match = re.search(r"TYPE:\s*(table|diagram|graph|text)", lines[0], re.IGNORECASE)
                if kind_match:
                    kind = kind_match.group(1).lower()
                # Remove TYPE line from markdown
                markdown = "\n".join(lines[1:]).strip()

            return {
                "sha256": sha256,
                "kind": kind,
                "markdown": markdown,
            }

        except Exception as e:
            if attempt == 0:
                logger.warning("Retry %s after error: %s", path.name, e)
                continue
            else:
                raise

    # Should not reach here
    raise RuntimeError("Unexpected: retry loop completed without success or exception")


def main():
    """CLI entry point."""
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    )

    transcripts = transcribe_images()

    # Print detailed table
    print(f"\n{'File':<40} {'Kind':<10} {'Tokens':<8} {'Title':<30} {'First line'}")
    print("=" * 120)

    for rel_path, transcript in sorted(transcripts.items()):
        kind = transcript.get("kind", "unknown")
        markdown = transcript.get("markdown", "")

        # Count tokens (rough estimate: words)
        n_tokens = len(markdown.split())

        # Extract title (first # heading)
        title = ""
        for line in markdown.split("\n"):
            if line.strip().startswith("# "):
                title = line.strip()[2:].strip()
                break

        # First table row or first 2 lines
        first_line = ""
        lines = markdown.split("\n")
        for line in lines:
            if line.strip().startswith("|"):
                first_line = line.strip()[:50]
                break
        if not first_line and lines:
            first_line = " | ".join(l.strip()[:40] for l in lines[:2] if l.strip())

        print(f"{rel_path:<40} {kind:<10} {n_tokens:<8} {title[:28]:<30} {first_line[:50]}")


if __name__ == "__main__":
    main()