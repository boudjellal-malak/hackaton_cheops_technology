"""Tests for ecr.text_utils."""

from ecr.text_utils import (
    normalize_text,
    tokenize,
    extract_numbers,
    extract_refs,
    detect_vehicle,
)


def test_normalize_text():
    """Test text normalization."""
    # Lowercase and unidecode
    assert normalize_text("ÉCURIE") == "ecurie"

    # NBSP and narrow NBSP
    assert normalize_text("2\u00a0000") == "2000"
    assert normalize_text("2\u202f000") == "2000"

    # n·m -> nm
    assert normalize_text("25 N·m") == "25 nm"
    assert normalize_text("25 N.m") == "25 nm"

    # En-dash and em-dash -> hyphen
    assert normalize_text("70–80") == "70-80"
    assert normalize_text("70—80") == "70-80"

    # Decimal comma -> dot
    assert normalize_text("11,5") == "11.5"
    assert normalize_text("0,60") == "0.60"

    # Thousands groups
    assert normalize_text("2 000") == "2000"
    assert normalize_text("12 345") == "12345"

    # Collapse spaces
    assert normalize_text("  multiple   spaces  ") == "multiple spaces"


def test_tokenize():
    """Test tokenization."""
    # Basic tokenization
    tokens = tokenize("Filtre ECR-OF-V8-01")
    assert "ecr-of-v8-01" in tokens
    assert "v8" in tokens
    assert "filtre" in tokens

    # Stopwords removed
    tokens = tokenize("le filtre de la voiture")
    assert "le" not in tokens
    assert "la" not in tokens
    assert "de" not in tokens
    assert "filtre" in tokens
    assert "voiture" in tokens

    # Compound tokens split
    tokens = tokenize("ECR-V8T")
    assert "ecr-v8t" in tokens
    assert "ecr" in tokens
    assert "v8t" in tokens


def test_extract_numbers():
    """Test number extraction."""
    # Basic numbers
    assert extract_numbers("25 N·m") == {"25"}
    assert extract_numbers("11,5 L") == {"11.5"}
    assert extract_numbers("0,60 mm") == {"0.60"}

    # Ranges
    assert extract_numbers("70–80 °C") == {"70-80"}
    assert extract_numbers("70-80") == {"70-80"}

    # Thousands
    assert extract_numbers("2 000 km") == {"2000"}

    # Ignore years 1900-2100
    assert extract_numbers("en 2026") == set()
    assert extract_numbers("1999") == set()

    # Ignore dates
    assert extract_numbers("19/09/2025") == set()

    # Numbers in IDs are not extracted
    assert extract_numbers("S25") == set()
    assert extract_numbers("V8T") == set()
    assert extract_numbers("ECR-OF-V8-01") == set()

    # Complex example from acceptance
    assert extract_numbers("11,5 L et 25 N·m, 70–80 °C") == {"11.5", "25", "70-80"}

    # Another from acceptance
    assert extract_numbers("Sirocco S25, moteur ECR-V6T, 2 000 km") == {"2000"}


def test_extract_refs():
    """Test reference extraction."""
    # Basic refs
    refs = extract_refs("FT-IGN-010")
    assert "FT-IGN-010" in refs

    # Multiple refs
    refs = extract_refs("Voir FT-IGN-010 et PRO-M26-OIL-01")
    assert "FT-IGN-010" in refs
    assert "PRO-M26-OIL-01" in refs

    # Part IDs
    refs = extract_refs("ECR-OF-V8-01")
    assert "ECR-OF-V8-01" in refs

    # No refs
    refs = extract_refs("no references here")
    assert len(refs) == 0


def test_detect_vehicle():
    """Test vehicle detection."""
    # Canonical names
    assert detect_vehicle("Mistral M26") == "Mistral M26"
    assert detect_vehicle("Sirocco S25") == "Sirocco S25"
    assert detect_vehicle("Libeccio L24") == "Libeccio L24"

    # Aliases
    assert detect_vehicle("bougies de la Sirocco") == "Sirocco S25"
    assert detect_vehicle("moteur V8T") == "Mistral M26"
    assert detect_vehicle("ECR-L4T") == "Libeccio L24"

    # Case insensitive
    assert detect_vehicle("SIROCCO") == "Sirocco S25"

    # No vehicle
    assert detect_vehicle("no vehicle here") is None


def test_corpus_examples():
    """Test on real corpus strings."""
    # Decimal comma from BoP_notes.md (negative value)
    line = "Impact : -0,08 s par tour environ pour le lest sur un tour de 1:47."
    numbers = extract_numbers(line)
    assert "-0.08" in numbers

    # N·m from boite_ECR-S6_specifications.md
    line = "| Couple bouchon de vidange | 25 N·m |"
    numbers = extract_numbers(line)
    assert "25" in numbers

    # Range (synthetic but realistic)
    line = "Température d'alerte : 120-130 °C"
    numbers = extract_numbers(line)
    assert "120-130" in numbers