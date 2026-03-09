import time
from google import genai
from config import GEMINI_API_KEY, MODEL_NAME

client = genai.Client(api_key=GEMINI_API_KEY)


def extract_triples(text: str, max_retries: int = 3) -> list[tuple[str, str, str]]:
    """
    Use LLM to extract knowledge graph triples from text.
    Returns a list of (entity1, relation, entity2) tuples.
    Includes retry logic for rate limit errors.
    """
    prompt = f"""You are a knowledge graph extraction expert.
Extract all knowledge graph triples from the following text.

Rules:
- Each triple must be on its own line
- Format: Entity1 | Relation | Entity2
- Use clear, concise entity names
- Use descriptive relationship names (e.g., "treats", "causes", "is_part_of")
- Extract ALL meaningful relationships
- Do NOT include any headers, numbering, or extra text — only triples

Text:
{text}
"""

    for attempt in range(max_retries):
        try:
            response = client.models.generate_content(
                model=MODEL_NAME,
                contents=prompt,
            )
            content = response.text or ""
            break
        except Exception as e:
            if "429" in str(e) and attempt < max_retries - 1:
                wait_time = (attempt + 1) * 15  # 15s, 30s, 45s
                print(f"Rate limited. Waiting {wait_time}s before retry...")
                time.sleep(wait_time)
            else:
                raise
    else:
        return []

    triples = []
    for line in content.strip().split("\n"):
        line = line.strip()
        if not line:
            continue

        parts = line.split("|")
        if len(parts) == 3:
            entity1 = parts[0].strip()
            relation = parts[1].strip()
            entity2 = parts[2].strip()

            if entity1 and relation and entity2:
                triples.append((entity1, relation, entity2))

    return triples
