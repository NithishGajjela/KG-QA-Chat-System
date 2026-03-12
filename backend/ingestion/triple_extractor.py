import time
from google import genai
from config import GEMINI_API_KEY, MODEL_NAME

client = genai.Client(api_key=GEMINI_API_KEY)


def clean_chunk_for_extraction(text: str, max_retries: int = 3) -> str:
    """
    Pre-process a raw text chunk using LLM to resolve pronouns and
    ambiguous references before triple extraction.
    This ensures entities like 'he', 'she', 'it' are replaced with
    their actual names, making extraction work on any document structure.
    """
    prompt = f"""You are a text pre-processor for knowledge graph extraction.

Your task is to rewrite the text below so that:
1. Every pronoun (he, she, it, they, his, her, its) is replaced with the actual entity name
2. Every vague reference ("the scientist", "the physicist", "the author") is replaced with the actual name
3. Sentences are kept factual and clear
4. Do NOT add new information
5. Do NOT remove any facts
6. Output ONLY the rewritten text, nothing else

Text:
{text}
"""
    for attempt in range(max_retries):
        try:
            response = client.models.generate_content(
                model=MODEL_NAME,
                contents=prompt,
            )
            return response.text.strip() if response.text else text
        except Exception as e:
            if "429" in str(e) and attempt < max_retries - 1:
                wait_time = (attempt + 1) * 15
                print(f"Rate limited on pre-processing. Waiting {wait_time}s...")
                time.sleep(wait_time)
            else:
                return text  # fallback to original if pre-processing fails
    return text


def extract_triples(text: str, max_retries: int = 3) -> list[dict]:
    """
    Use LLM to extract knowledge graph triples from text.
    Pre-processes text first to resolve pronouns and ambiguous references.
    Returns a list of dicts with entity1, relation, entity2, confidence.
    """

    # Step 1: Clean the chunk to resolve pronouns and vague references
    cleaned_text = clean_chunk_for_extraction(text)

    # Step 2: Extract triples from cleaned text
    prompt = f"""You are a knowledge graph extraction expert.
Extract factual triples from the text below.

Output ONLY lines in this exact format:
Entity1 | RELATION | Entity2 | Confidence

Rules:
- Entity1 and Entity2 must be real, specific named things:
  people, places, organizations, dates, awards, theories, events
- RELATION must be a specific factual verb in UPPERCASE_WITH_UNDERSCORES
- Confidence is a float 0.0 to 1.0
- Only extract triples DIRECTLY stated in the text
- Do NOT infer or combine facts from different sentences
- Do NOT use pronouns as entities: he, she, it, they, his, her, its
- Do NOT use vague entities: paper, research, study, work, author,
  document, text, section, thing, concept, idea
- Do NOT create triples where Entity1 is a body part or possession
  instead of the actual person (e.g. use "Albert Einstein" not "Einstein's brain")
- Each triple must make logical sense as a standalone fact

Good examples:
Albert Einstein | BORN_IN | Ulm | 0.99
Albert Einstein | DEVELOPED | Theory of Relativity | 0.97
Albert Einstein | WON | Nobel Prize in Physics | 0.99
Albert Einstein | MARRIED | Mileva Maric | 0.99
Theory of Relativity | PUBLISHED_IN | 1915 | 0.95

Bad examples (do NOT do this):
Einstein's brain | MARRIED | Mileva Maric | 0.8
He | DEVELOPED | Theory | 0.7
The scientist | LIVED_IN | Princeton | 0.8

Text:
{cleaned_text}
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
                wait_time = (attempt + 1) * 15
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
        if len(parts) >= 3:
            entity1 = parts[0].strip()
            relation = parts[1].strip()
            entity2 = parts[2].strip()
            confidence = 0.75
            if len(parts) >= 4:
                try:
                    confidence = float(parts[3].strip())
                except Exception:
                    confidence = 0.75

            # Filter low confidence
            if confidence < 0.5:
                continue

            # Filter pronouns as entities
            vague = {"he", "she", "it", "they", "this", "that", "these",
                     "those", "we", "i", "him", "her", "them", "his", "its"}
            if entity1.lower() in vague or entity2.lower() in vague:
                continue

            # Filter possessives referring to body parts or abstractions
            bad_suffixes = ["'s brain", "'s body", "'s work", "'s research",
                            "'s study", "'s paper", "'s mind"]
            skip = False
            for suffix in bad_suffixes:
                if entity1.lower().endswith(suffix) or entity2.lower().endswith(suffix):
                    skip = True
                    break
            if skip:
                continue

            # Filter very short entities
            if len(entity1) < 2 or len(entity2) < 2:
                continue

            if entity1 and relation and entity2:
                triples.append({
                    "entity1": entity1,
                    "relation": relation,
                    "entity2": entity2,
                    "confidence": confidence,
                })

    return triples