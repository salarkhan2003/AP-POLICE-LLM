"""Query preprocessing and expansion for police/legal terminology.

Normalizes abbreviations, expands common terms, and handles variations
without changing user intent. Does NOT hallucinate legal terminology.
"""

import re
import logging

logger = logging.getLogger(__name__)

# Police/legal abbreviation mappings
ABBREVIATION_MAP = {
    # Core police terms
    "fir": "first information report",
    "fir s": "first information reports",
    "ncr": "non cognizable report",
    "sho": "station house officer",
    "sop": "standard operating procedure",
    "sops": "standard operating procedures",
    "crpc": "code of criminal procedure",
    "bnss": "bharatiya nagarik suraksha sanhita",
    "bns": "bharatiya nyaya sanhita",
    "ipc": "indian penal code",
    "jj act": "juvenile justice act",
    "pocso": "protection of children from sexual offences",
    "mla": "member of legislative assembly",
    "mp": "member of parliament",
    "dgpo": "director general of police",
    "dgp": "director general of police",
    "ig": "inspector general",
    "dig": "deputy inspector general",
    "ssp": "senior superintendent of police",
    "sp": "superintendent of police",
    "asp": "additional superintendent of police",
    "dsp": "deputy superintendent of police",
    "ti": "town inspector",
    "si": "sub inspector",
    "asi": "assistant sub inspector",
    "hc": "head constable",
    "pc": "police constable",

    # Legal procedure
    "bail": "bail application",
    "anticipatory bail": "anticipatory bail application",
    "charge sheet": "charge sheet under section 173",
    "chargesheet": "charge sheet under section 173",
    "remand": "police remand",
    "custody": "police custody",
    "magistrate": "judicial magistrate",
    "sessions judge": "sessions court judge",
    "high court": "high court",
    "supreme court": "supreme court of india",

    # Investigation terms
    "panchnama": "panchnama inquest report",
    "spot panchanama": "spot inspection panchnama",
    "seizure memo": "seizure memorandum",
    "search warrant": "search warrant authorization",
    "test identification": "test identification parade",
    "tip": "test identification parade",
    "dying declaration": "dying declaration statement",
    "confession": "confession statement",
    "section 161": "section 161 crpc statement",
    "section 164": "section 164 crpc statement",
    "section 173": "section 173 crpc charge sheet",
    "section 154": "section 154 crpc fir",
    "section 144": "section 144 crpc order",
    "section 41": "section 41 crpc arrest",
}

# Common misspellings and variations
SPELLING_FIXES = {
    "bharatiya nyaya sanhita": "bharatiya nyaya sanhita",
    "bhartiya nyaya sanhita": "bharatiya nyaya sanhita",
    "bhartiya nagarik suraksha sanhita": "bharatiya nagarik suraksha sanhita",
    "bharatiya nagarik suraksha": "bharatiya nagarik suraksha sanhita",
    "fir registration": "first information report registration",
    "fir reg": "first information report registration",
}


def expand_query(query: str) -> str:
    """Expand query with synonyms and normalized terminology.

    Adds expanded terms in parentheses to help retrieval without
    changing the original query meaning.
    """
    query_lower = query.lower().strip()
    expansions = []

    # Check for abbreviations and add expansion
    for abbr, expansion in ABBREVIATION_MAP.items():
        if abbr in query_lower:
            if expansion not in query_lower:
                expansions.append(expansion)

    # Build expanded query
    if expansions:
        expansion_text = " OR ".join(set(expansions))
        return f"{query} ({expansion_text})"

    return query


def normalize_query(query: str) -> str:
    """Normalize query text for better matching.

    - Fixes common misspellings
    - Normalizes whitespace
    - Preserves case for proper nouns
    """
    normalized = query.strip()
    normalized = re.sub(r"\s+", " ", normalized)

    # Fix common misspellings
    for wrong, correct in SPELLING_FIXES.items():
        normalized = re.sub(re.escape(wrong), correct, normalized, flags=re.IGNORECASE)

    return normalized


def extract_keywords(query: str) -> list[str]:
    """Extract meaningful keywords from query for BM25.

    Removes stop words and extracts content-bearing terms.
    """
    stop_words = {
        "the", "a", "an", "is", "are", "was", "were", "be", "been", "being",
        "have", "has", "had", "do", "does", "did", "will", "would", "could",
        "should", "may", "might", "shall", "can", "to", "of", "in", "for",
        "on", "with", "at", "by", "from", "as", "into", "through", "during",
        "before", "after", "above", "below", "between", "and", "or", "but",
        "if", "not", "no", "nor", "so", "yet", "both", "either", "neither",
        "each", "every", "all", "any", "few", "more", "most", "other", "some",
        "such", "than", "too", "very", "just", "about", "also", "what", "which",
        "who", "whom", "this", "that", "these", "those", "it", "its",
        "i", "me", "my", "mine", "we", "our", "ours", "you", "your", "yours",
        "he", "him", "his", "she", "her", "hers", "they", "them", "their",
        "how", "when", "where", "why", "are", "do", "does",
    }

    words = re.findall(r"\b[a-zA-Z]+\b", query.lower())
    keywords = [w for w in words if w not in stop_words and len(w) > 2]

    # Also keep important bigrams
    bigrams = []
    words_all = re.findall(r"\b[a-zA-Z]+\b", query.lower())
    for i in range(len(words_all) - 1):
        bigram = f"{words_all[i]} {words_all[i+1]}"
        if bigram in ABBREVIATION_MAP or any(
            term in bigram for term in ["section", "chapter", "rule", "act"]
        ):
            bigrams.append(bigram)

    return keywords + bigrams


def preprocess_query(query: str, expand: bool = True) -> str:
    """Full query preprocessing pipeline.

    1. Normalize text
    2. Expand abbreviations
    """
    normalized = normalize_query(query)
    if expand:
        return expand_query(normalized)
    return normalized
