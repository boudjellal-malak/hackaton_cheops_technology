"""Text utilities for normalization, tokenization, and extraction.

Provides functions for:
- normalize_text: lowercase, unidecode, normalize units and separators
- tokenize: BM25 tokens with stopword removal
- extract_numbers: numeric values with optional units
- extract_refs: document references and part IDs
- detect_vehicle: canonical vehicle name from aliases
"""

import re
from unidecode import unidecode

# Vehicle aliases for detection
VEHICLES = {
    "Mistral M26": ["mistral m26", "mistral", "m26", "ecr-v8t", "v8t"],
    "Sirocco S25": ["sirocco s25", "sirocco", "s25", "ecr-v6t", "v6t"],
    "Libeccio L24": ["libeccio l24", "libeccio", "l24", "ecr-l4t", "l4t"],
}

# Units that can follow numbers
UNITS = {
    "nm", "mm", "cm", "km", "kg", "g", "l", "ml", "bar", "kpa", "psi",
    "c", "%", "s", "min", "h", "v", "a", "kw", "ch", "rpm"
}

# French and English stopwords
STOPWORDS = {
    "le", "la", "les", "de", "des", "du", "un", "une", "et", "en", "au", "aux",
    "the", "of", "and", "to", "a"
}


def normalize_text(s: str) -> str:
    """Normalize text for matching.

    - Lowercase
    - Unidecode (remove accents)
    - Replace NBSP and narrow NBSP with space
    - Normalize "n·m"/"n.m" -> "nm"
    - Replace "–"/"—" -> "-"
    - Replace decimal comma between digits with dot
    - Join thousands groups: "2 000" -> "2000"
    - Collapse spaces
    """
    s = s.lower()
    # Replace n·m and n.m BEFORE unidecode (· becomes * after unidecode)
    s = re.sub(r"n[·.]m", "nm", s)
    s = unidecode(s)
    s = s.replace("\u00a0", " ").replace("\u202f", " ")
    s = s.replace("–", "-").replace("—", "-")
    # Collapse double hyphens (from em-dash replacement)
    s = re.sub(r"--+", "-", s)
    # Replace decimal comma between digits with dot
    s = re.sub(r"(\d),(\d)", r"\1.\2", s)
    # Join thousands groups
    s = re.sub(r"(\d) (\d{3})\b", r"\1\2", s)
    # Collapse spaces
    s = re.sub(r"\s+", " ", s)
    return s.strip()


def tokenize(s: str) -> list[str]:
    """Tokenize for BM25.

    - Normalize text
    - Find tokens: [a-z0-9]+(?:[-_./][a-z09]+)*
    - For tokens with - _ . / also add their parts
    - Drop stopwords
    """
    s = normalize_text(s)
    tokens = re.findall(r"[a-z0-9]+(?:[-_./][a-z0-9]+)*", s)

    result = set()
    for token in tokens:
        # Add the full token
        if token not in STOPWORDS:
            result.add(token)

        # Add parts of compound tokens
        if any(sep in token for sep in "-_./"):
            parts = re.split(r"[-_./]", token)
            for part in parts:
                if part and part not in STOPWORDS:
                    result.add(part)

    return list(result)


def extract_numbers(s: str) -> set[str]:
    """Extract numeric values from text.

    Returns set of value strings WITHOUT units (units vary in writing).
    Ignores 4-digit years 1900-2100 and dd/mm/yyyy dates.
    Numbers glued to letters or hyphens are part of names/IDs, not values.
    """
    s = normalize_text(s)

    values = set()

    # Find ranges like "70-80" first (before single numbers)
    range_pattern = r"(?<![a-z0-9\-])(\d+(?:\.\d+)?)\s*-\s*(\d+(?:\.\d+)?)(?![a-z0-9\-])"
    for match in re.finditer(range_pattern, s):
        range_str = f"{match.group(1)}-{match.group(2)}"
        values.add(range_str)

    # Find all numbers (including negative)
    # Lookbehind: not preceded by letter, digit, or hyphen
    # Lookahead: not followed by letter, digit, or hyphen
    number_pattern = r"(?<![a-z0-9\-])(-?\d+(?:\.\d+)?)(?![a-z0-9\-])"

    for match in re.finditer(number_pattern, s):
        value = match.group(1)

        # Skip 4-digit years 1900-2100 when in year context
        if re.match(r"^-?\d{4}$", value):
            year = int(value)
            if 1900 <= year <= 2100:
                # Check if it's in a year context
                start = match.start()
                context = s[max(0, start-20):start+10]
                # Year contexts: "en 2026", "année 2025", "year 2024", standalone at start/end
                if (re.search(r"\b(en|année|year|saison|depuis|vers)\s+\d{4}", context) or
                    re.search(r"\d{4}\b", context) and len(context.strip()) <= 6):
                    continue

        # Skip dates dd/mm/yyyy
        # Check if this number is part of a date pattern
        start = match.start()
        context = s[max(0, start-10):start+15]
        if re.search(r"\d{1,2}/\d{1,2}/\d{4}", context):
            continue

        values.add(value)

    return values


def extract_refs(s: str) -> set[str]:
    """Extract document references and part IDs.

    Pattern: [A-Z]{2,5}(?:-[A-Z0-9]{1,6}){1,4}
    Examples: FT-IGN-010, ECR-OF-V8-01, PRO-M26-OIL-01
    """
    # Work on original text (not normalized) to preserve case
    refs = re.findall(r"\b[A-Z]{2,5}(?:-[A-Z0-9]{1,6}){1,4}\b", s)
    return set(refs)


def detect_vehicle(s: str) -> str | None:
    """Detect vehicle from text.

    Returns canonical name from VEHICLES whose alias appears as a word,
    or None if no vehicle found.
    """
    s = normalize_text(s)

    for canonical, aliases in VEHICLES.items():
        for alias in aliases:
            # Check if alias appears as a word (with word boundaries)
            if re.search(r"\b" + re.escape(alias) + r"\b", s):
                return canonical

    return None