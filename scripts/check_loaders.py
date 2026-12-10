#!/usr/bin/env python3
"""Throwaway script to check all files in SOURCES_DIR with load_markdown.

Prints a table: file | format | chars | first heading | has "Réf" (yes/no)
Plus totals per format and list of non-PNG files with < 200 chars.
"""

import sys
from pathlib import Path
from collections import defaultdict

# Add project root to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from ecr.ingest.loaders import load_markdown
from ecr.config import get_settings


def main():
    settings = get_settings()
    sources_dir = settings.sources_dir

    if not sources_dir.exists():
        print(f"ERROR: SOURCES_DIR does not exist: {sources_dir}")
        sys.exit(1)

    # Empty transcripts (PNG files will return empty)
    transcripts = {}

    # Collect all files
    all_files = sorted(sources_dir.rglob("*"))
    all_files = [f for f in all_files if f.is_file()]

    print(f"Found {len(all_files)} files in {sources_dir}\n")
    print(f"{'File':<50} {'Format':<8} {'Chars':<8} {'First heading':<40} {'Has Réf':<8}")
    print("=" * 120)

    # Track stats
    format_counts = defaultdict(int)
    format_chars = defaultdict(int)
    short_files = []

    for path in all_files:
        suffix = path.suffix.lower()
        format_counts[suffix] += 1

        try:
            md, page_count = load_markdown(path, transcripts)
            chars = len(md)
            format_chars[suffix] += chars

            # Extract first heading
            first_heading = ""
            for line in md.split("\n"):
                line = line.strip()
                if line.startswith("#"):
                    first_heading = line[:38] + "..." if len(line) > 40 else line
                    break

            # Check for "Réf"
            has_ref = "yes" if "Réf" in md else "no"

            # Truncate filename for display
            display_name = str(path.relative_to(sources_dir))
            if len(display_name) > 48:
                display_name = "..." + display_name[-45:]

            print(f"{display_name:<50} {suffix:<8} {chars:<8} {first_heading:<40} {has_ref:<8}")

            # Track short non-PNG files
            if suffix != ".png" and chars < 200:
                short_files.append((display_name, suffix, chars))

        except Exception as e:
            print(f"{path.name:<50} {suffix:<8} ERROR: {e}")

    # Print totals
    print("\n" + "=" * 120)
    print("TOTALS PER FORMAT:")
    for fmt in sorted(format_counts.keys()):
        print(f"  {fmt}: {format_counts[fmt]} files, {format_chars[fmt]} chars")

    # Print short files
    if short_files:
        print(f"\nNON-PNG FILES WITH < 200 CHARS ({len(short_files)}):")
        for name, fmt, chars in short_files:
            print(f"  {name} ({fmt}): {chars} chars")
    else:
        print("\nNo non-PNG files with < 200 chars.")


if __name__ == "__main__":
    main()