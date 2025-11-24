"""
Utility module for extracting synonyms from dictionary descriptions.
"""

import re
from typing import List, Union


def extract_synonyms(description: Union[str, List[dict]]) -> List[str]:
    """
    Extract synonyms from a description text.
    
    Handles two formats:
    - String: plain text description
    - List[dict]: formatted description with text blocks (from PDF parsing)
    
    Synonyms are indicated by "SYN:" followed by comma-separated terms.
    The synonym list typically ends with a period or other punctuation.
    
    Args:
        description: Either a string or a list of text blocks with formatting info
        
    Returns:
        List of synonym terms (cleaned and stripped)
        
    Examples:
        >>> extract_synonyms("Some text. SYN: word1, word2. More text.")
        ['word1', 'word2']
        
        >>> extract_synonyms("Text with SYN: only_one. End.")
        ['only_one']
    """
    # Convert formatted description to plain text if needed
    if isinstance(description, list):
        description = "".join([block.get("text", "") for block in description])
    
    if not isinstance(description, str):
        return []
    
    # Pattern to match "SYN:" followed by synonyms until punctuation or special markers
    # Synonyms are separated by commas and the list typically ends with . or other markers like ↑ [ etc.
    pattern = r'SYN:\s*([^.↑\[]+)'
    
    match = re.search(pattern, description)
    if not match:
        return []
    
    synonyms_text = match.group(1)
    
    # Split by comma and clean each synonym
    synonyms = [
        syn.strip() 
        for syn in synonyms_text.split(',')
        if syn.strip()
    ]
    
    # Additional cleanup: remove trailing punctuation from last synonym
    if synonyms:
        synonyms[-1] = synonyms[-1].rstrip('.;:')
    
    return synonyms


def test_extract_synonyms():
    """Test cases for synonym extraction."""
    test_cases = [
        ("SYN: ääbe, ääbezi. b) flach", ["ääbe", "ääbezi"]),
        ("text. SYN: chomlig. ↑ ggattiget", ["chomlig"]),
        ("SYN: aazǜnte, brene, bübele, füüre, fürtüüfle. ↑tüüfḷhiile.", 
         ["aazǜnte", "brene", "bübele", "füüre", "fürtüüfle"]),
        ("No synonyms here.", []),
        ("Multiple. SYN: owa, wua. ↑ miera", ["owa", "wua"]),
        ("SYN: aphaa, preschtiere, toole, uushaḷte, vùrbùtze. ↑ häbe", 
         ["aphaa", "preschtiere", "toole", "uushaḷte", "vùrbùtze"]),
        ("Text [source] SYN: word1. [more]", ["word1"]),
    ]
    
    passed = 0
    failed = 0
    
    for description, expected in test_cases:
        result = extract_synonyms(description)
        if result == expected:
            passed += 1
            print(f"✓ PASS: {description[:50]}... -> {result}")
        else:
            failed += 1
            print(f"✗ FAIL: {description[:50]}...")
            print(f"  Expected: {expected}")
            print(f"  Got:      {result}")
    
    print(f"\nTest Results: {passed} passed, {failed} failed")
    return failed == 0


if __name__ == "__main__":
    test_extract_synonyms()
