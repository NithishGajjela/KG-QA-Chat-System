# backend/query/query_normalizer.py

import re
from google import genai
from config import GEMINI_API_KEY, MODEL_NAME

client = genai.Client(api_key=GEMINI_API_KEY)


def normalize_query(question: str) -> str:
    """
    Cleans and standardizes a user question using LLM.

    - Fixes spelling and grammar
    - Expands abbreviations (e.g., AI → artificial intelligence)
    - Returns original question if anything fails
    """
    prompt = f"""Fix any typos, spelling mistakes, or grammar issues in this question.
Expand abbreviations (e.g. "AI" → "artificial intelligence").
Output ONLY the corrected question. Nothing else.

Question: {question}
Corrected:"""

    try:
        response = client.models.generate_content(
            model=MODEL_NAME,
            contents=prompt
        )

        result = response.text.strip() if response.text else question

        # Safety check: avoid extreme or invalid outputs
        if len(result) > len(question) * 3 or len(result) < 3:
            return question

        return result

    except Exception:
        return question


def get_entity_search_terms(question: str, stored_entities: list[str]) -> list[str]:
    """
    Generates deterministic search terms based on actual stored graph entities.

    - Extracts the main topic from the question
    - Matches it against existing Neo4j entity names
    - Returns up to 3 closest matches (guaranteed to exist in graph)
    - Falls back to keyword extraction if no match is found
    """
    if not stored_entities:
        return _simple_keyword_extract(question)

    topic = _extract_topic(question)
    if not topic:
        return _simple_keyword_extract(question)

    topic_lower = topic.lower()

    # Match against stored entities using partial and keyword overlap
    matches = [
        entity for entity in stored_entities
        if topic_lower in entity.lower()
        or entity.lower() in topic_lower
        or any(
            word in entity.lower()
            for word in topic_lower.split()
            if len(word) > 3
        )
    ]

    if matches:
        # Sort by similarity (length difference heuristic)
        matches.sort(key=lambda e: abs(len(e) - len(topic)))
        return matches[:3]

    return _simple_keyword_extract(question)


def _extract_topic(question: str) -> str:
    """
    Extracts the main topic phrase by removing common question prefixes.
    """
    prefixes = [
        r"^what (is|are|was|were)\s+(a|an|the)?\s*",
        r"^who (is|are|was|were)\s+(a|an|the)?\s*",
        r"^how (does|do|did)\s+(a|an|the)?\s*",
        r"^(define|explain|describe|tell me about)\s+(a|an|the)?\s*",
        r"^what (are the )?(advantages|features|goals|types|examples) of\s+",
    ]

    cleaned = question.lower().strip().rstrip("?!.")
    for pattern in prefixes:
        cleaned = re.sub(pattern, "", cleaned, flags=re.IGNORECASE).strip()

    return cleaned


def _simple_keyword_extract(question: str) -> list[str]:
    """
    Fallback method when no stored entities are available.

    - Returns extracted topic as a single search term
    """
    topic = _extract_topic(question)
    return [topic] if topic else []