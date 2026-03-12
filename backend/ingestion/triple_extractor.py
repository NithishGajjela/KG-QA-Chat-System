import time
from google import genai
from config import GEMINI_API_KEY, MODEL_NAME

client = genai.Client(api_key=GEMINI_API_KEY)


def clean_chunk_for_extraction(text: str, max_retries: int = 3) -> str:
    """
    Pre-process a raw text chunk using LLM to resolve pronouns and
    ambiguous references before triple extraction.
    """
    prompt = f"""You are a text pre-processor for knowledge graph extraction.

Your task is to rewrite the text below so that:
1. Every pronoun (he, she, it, they, his, her, its) is replaced with the actual entity name
2. Every vague reference ("the scientist", "the system", "the technology", "this") is replaced with the actual topic name
3. For numbered or bulleted lists, make the subject of each item explicit
   Example: "1. Scalability: ability to expand" → "Distributed computing has advantage: Scalability means ability to expand"
4. For section headings followed by bullet points, attach the heading as the subject of each bullet
   Example: Section "Grid Computing" + bullet "uses middleware" → "Grid computing uses middleware"
5. Sentences are kept factual and clear
6. Do NOT add new information
7. Do NOT remove any facts
8. Output ONLY the rewritten text, nothing else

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
                return text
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
    prompt = f"""You are a knowledge graph extraction expert for technical and educational documents.

Extract ALL factual triples from the text below.

Output ONLY lines in this exact format:
Entity1 | RELATION | Entity2 | Confidence

CRITICAL RULES:
- Extract EVERY fact stated — do not skip any
- Entity1 and Entity2 must be specific named concepts, technologies, or things
- RELATION must be a specific factual verb in UPPERCASE_WITH_UNDERSCORES
- Confidence is a float 0.0 to 1.0 (how clearly stated in text)
- Only extract triples DIRECTLY stated in the text
- Do NOT use pronouns: he, she, it, they, his, her, its, this, that
- Do NOT use vague entities: paper, research, study, work, author, document, text, section, thing

SPECIAL RULES FOR LECTURE NOTES / TECHNICAL DOCS:
1. For definitions: extract "X | IS_DEFINED_AS | definition"
   Example: "Utility computing is the type where service provider charges based on usage"
   → utility computing | IS_DEFINED_AS | pay per use service model | 0.97
   → utility computing | CHARGES_BASED_ON | usage | 0.97
   → utility computing | PROVIDED_BY | service provider | 0.90

2. For goals: extract "X | HAS_GOAL | goal"
   Example: "The goal of edge computing is to bring computation to network edge"
   → edge computing | HAS_GOAL | bring computation to network edge | 0.97
   → edge computing | REDUCES | long distance communication | 0.95

3. For numbered/bulleted advantages or features:
   Example: "Distributed computing advantages: 1. Scalability 2. Redundancy"
   → distributed computing | HAS_ADVANTAGE | scalability | 0.97
   → distributed computing | HAS_ADVANTAGE | redundancy | 0.97
   → scalability | MEANS | ability to expand system by adding machines | 0.95
   → redundancy | MEANS | multiple machines provide same service | 0.95

4. For comparisons:
   Example: "Grid computing supports parallel use of computers while cloud computing delivers unified service"
   → grid computing | SUPPORTS | parallel use of computers | 0.95
   → cloud computing | DELIVERS | unified service | 0.95
   → cloud computing | DIFFERS_FROM | grid computing | 0.90

5. For "also called as" or alternate names:
   → fog computing | ALSO_CALLED | fogging | 0.99

6. For types/categories:
   Example: "Cluster computing is a kind of HPC"
   → cluster computing | IS_A | high performance computing | 0.99

Good examples for THIS type of document:
distributed computing | HAS_GOAL | make network work as single computer | 0.97
distributed computing | HAS_ADVANTAGE | scalability | 0.97
distributed computing | HAS_ADVANTAGE | redundancy | 0.97
scalability | MEANS | ability to expand by adding machines | 0.95
grid computing | USES | middleware | 0.97
grid computing | PROVIDES | access control | 0.90
grid computing | PROVIDES | security | 0.90
utility computing | CHARGES_BASED_ON | usage | 0.97
utility computing | INVOLVES | renting of resources | 0.95
edge computing | REDUCES | long distance communication | 0.95
edge computing | MOVES_PROCESSES_TO | user device | 0.95
fog computing | ACTS_AS | computational structure between cloud and devices | 0.95
fog computing | HAS_GOAL | improve network efficiency | 0.97
quantum computing | IS | millions of times faster than supercomputers | 0.95
cluster computing | USES | message passing interface | 0.95
cluster computing | CONSISTS_OF | same type processor machines | 0.97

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
        if not line or line.startswith("#") or line.startswith("//"):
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