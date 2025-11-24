"""
Utility module for extracting synonyms from dictionary descriptions.
"""

import re
from typing import List, Union


def extract_synonyms(description: Union[str, List[dict]]) -> List[str]:
    """
    Extract synonyms from a description text.

    Synonyms appear in two patterns:
    1. After "SYN:" - comma-separated list that can span multiple subsections
    2. After "↑" - reference markers indicating related words

    Note: Markers like a), b), indicate different definitions, not synonyms.
    Within the SYN section, subsections like "b) verb1, verb2:" contain actual synonyms.

    Args:
        description: Either a string or a list of text blocks with formatting info

    Returns:
        List of synonym terms (cleaned and stripped)

    Examples:
        >>> extract_synonyms("SYN: word1, word2. More text.")
        ['word1', 'word2']

        >>> extract_synonyms("SYN: tschädere. b) klirren, scheppern: explanation")
        ['tschädere', 'klirren', 'scheppern']
    """
    # Convert formatted description to plain text if needed
    if isinstance(description, list):
        description = "".join([block.get("text", "") for block in description])

    if not isinstance(description, str):
        return []

    synonyms = []

    # Pattern 1: Extract the entire SYN section
    # Capture from "SYN:" until we hit "; ↑" or source brackets "[" or end of string
    syn_pattern = r"SYN:\s*(.+?)(?:;\s*↑|\s*\[|$)"
    syn_match = re.search(syn_pattern, description, re.DOTALL)

    if syn_match:
        syn_section = syn_match.group(1).strip()

        # Remove ". ↑word" patterns and any trailing ". ↑ word" patterns
        # These separate synonym list from references
        # The ↑ references will be captured separately below
        syn_section = re.sub(r"\.\s*↑\s*\S+", ".", syn_section)

        # Process the SYN section:
        # 1. Split by periods followed by subsection markers (a), b), etc.) or end
        # 2. Within each part, extract comma-separated terms before colons

        # First, handle "ev. gar" which introduces additional synonyms
        syn_section = re.sub(r"\s+ev\.\s+gar\s+", ", ", syn_section)

        # Split into segments by ". " followed by lowercase letter and ")"
        segments = re.split(r"\.\s+(?=[a-z]\))", syn_section)

        for segment in segments:
            segment = segment.strip()
            if not segment:
                continue

            # Remove subsection marker if present (e.g., "b) " at start)
            segment = re.sub(r"^[a-z]\)\s*", "", segment)

            # Extract text before colon (synonyms come before explanations)
            before_colon = segment.split(":")[0]

            # Remove any trailing period or remaining ↑ references
            before_colon = before_colon.rstrip(".")
            before_colon = re.sub(r"\s*↑.*$", "", before_colon)

            # Split by comma to get individual synonyms
            parts = [p.strip() for p in before_colon.split(",")]

            for part in parts:
                if part and is_valid_synonym(part):
                    synonyms.append(part)

    # Pattern 2: Extract words preceded by ↑ (reference marker)
    arrow_pattern = r"↑\s*([^\s.,;:↑\[\(]+)"
    for match in re.finditer(arrow_pattern, description):
        ref_word = match.group(1).strip()
        if ref_word and ref_word not in synonyms:
            synonyms.append(ref_word)

    return synonyms


def is_valid_synonym(word: str) -> bool:
    """Check if a word looks like a valid synonym (not a description fragment)."""
    # Reject if it contains certain patterns that indicate it's not a synonym
    invalid_patterns = [
        r"\(",  # Contains opening parenthesis
        r"\[",  # Contains opening bracket
        r"\d{4}",  # Contains a year (like 1913)
        r"d'",  # Starts with article (description fragment)
        r"\s{2,}",  # Multiple spaces (likely malformed)
    ]

    for pattern in invalid_patterns:
        if re.search(pattern, word):
            return False

    # Must have at least one letter
    if not re.search(r"[a-zA-ZäöüàèéìòùâêîôûäöüÄÖÜǜḷ]", word):
        return False

    return True


def test_extract_synonyms():
    """Test cases for synonym extraction."""
    test_cases = [
        ("SYN: ääbe, ääbezi. b) flach", ["ääbe", "ääbezi", "flach"]),
        ("text. SYN: chomlig. ↑ ggattiget", ["chomlig", "ggattiget"]),
        (
            "SYN: aazǜnte, brene, bübele, füüre, fürtüüfle. ↑tüüfḷhiile.",
            ["aazǜnte", "brene", "bübele", "füüre", "fürtüüfle", "tüüfḷhiile"],
        ),
        ("No synonyms here.", []),
        ("Multiple. SYN: owa, wua. ↑ miera", ["owa", "wua", "miera"]),
        (
            "SYN: aphaa, preschtiere, toole, uushaḷte, vùrbùtze. ↑ häbe",
            ["aphaa", "preschtiere", "toole", "uushaḷte", "vùrbùtze", "häbe"],
        ),
        ("Text [source] SYN: word1. [more]", ["word1"]),
        # Complex case with subsections
        (
            "SYN: tschädere. b) klirren, scheppern, ev. gar zerschellen: d'Eisa het d'Blatteni rösch zämme grumt, d'Löffle u Gable i d'Chachla ihi gschmeizt, daß es fin a so tschätteret het (vs 1913,4); ↑vùrsprätzle",
            ["tschädere", "klirren", "scheppern", "zerschellen", "vùrsprätzle"],
        ),
        # Simplified realistic tests
        ("SYN: word1. ↑word2", ["word1", "word2"]),
        ("SYN: first, second. ↑third", ["first", "second", "third"]),
    ]

    passed = 0
    failed = 0

    for description, expected in test_cases:
        result = extract_synonyms(description)
        if result == expected:
            passed += 1
            print(f"✓ PASS: {description[:60]}...")
            print(f"        Result: {result}")
        else:
            failed += 1
            print(f"✗ FAIL: {description[:60]}...")
            print(f"  Expected: {expected}")
            print(f"  Got:      {result}")

    print(f"\nTest Results: {passed} passed, {failed} failed")
    return failed == 0


if __name__ == "__main__":
    test_extract_synonyms()
