import re
import time
from google import genai
from config import GEMINI_API_KEY, MODEL_NAME
from utils.domain_classifier import detect_domain
from utils.ontology_loader import get_ontology_prompt_fragment

client = genai.Client(api_key=GEMINI_API_KEY)


# CHANGE 1: Add domain-adaptive examples
def _get_domain_examples(domain: str) -> str:
    """
    Returns 4-5 extraction examples appropriate to the detected domain.
    Replaces the hardcoded CS-only examples in the prompt.
    """
    examples = {
        "general": """
distributed computing | HAS_GOAL | make network work as single computer | 0.97
edge computing | REDUCES | long distance communication | 0.95
neural network | IS_A | machine learning model | 0.99
python | USED_FOR | data science | 0.95
cloud computing | PROVIDES | on-demand resources | 0.97
""",
        "medical": """
aspirin | TREATS | headache | 0.97
hypertension | CAUSED_BY | high sodium diet | 0.90
metformin | PRESCRIBED_FOR | type 2 diabetes | 0.97
beta blockers | CONTRAINDICATED_WITH | asthma | 0.95
myocardial infarction | SYMPTOM_INCLUDES | chest pain | 0.97
""",
        "legal": """
plaintiff | FILED_AGAINST | defendant | 0.97
contract | GOVERNED_BY | civil law | 0.95
non-disclosure agreement | PROHIBITS | sharing confidential information | 0.97
arbitration clause | DEFINED_IN | service agreement | 0.90
breach of contract | RESULTS_IN | damages | 0.95
""",
    }
    return examples.get(domain, examples["general"])


def extract_triples(text: str, domain: str | None = None, max_retries: int = 3) -> list[dict]:
    """
    Extract knowledge graph triples from raw text.
    """

    if domain is None:
        domain = detect_domain(text)

    ontology_hint = get_ontology_prompt_fragment(domain) if domain != "general" else ""

    # CHANGE 2: New domain-based examples section
    domain_examples_section = f"""
EXTRACTION STYLE FOR THIS DOCUMENT (domain: {domain.upper()}):
- Use relation types that accurately describe the relationship in the text
- Do NOT force relations to match any predefined list
- Relations should be UPPERCASE_WITH_UNDERSCORES verb phrases
- Keep entities to 2-4 words maximum

Representative examples for this domain:
{_get_domain_examples(domain)}
"""

    # UPDATED PROMPT (removed old rules block, inserted new section)
    prompt = f"""You are a knowledge graph extraction expert for technical and educational documents.

BEFORE extracting triples, mentally rewrite the text so that:
1. Every pronoun (he, she, it, they, his, her, its) is replaced with the actual entity name
2. Every vague reference ("the system", "the technology", "this") is replaced with the actual topic
3. For numbered/bulleted lists, make the subject of each item explicit
4. For section headings followed by bullets, attach the heading as subject of each bullet

Then extract ALL factual triples from the mentally rewritten text.
{ontology_hint}

{domain_examples_section}

Output ONLY lines in this exact format:
Entity1 | RELATION | Entity2 | Confidence

CRITICAL RULES:
- Extract EVERY fact stated — do not skip any
- Entity1 and Entity2 must be specific named concepts, technologies, or things
- RELATION must be a specific factual verb in UPPERCASE_WITH_UNDERSCORES
- Confidence is a float 0.0 to 1.0
- Only extract triples DIRECTLY stated in the text
- Do NOT use pronouns: he, she, it, they, his, her, its, this, that
- Do NOT use vague entities: paper, research, study, work, author, document, text, section, thing

Text:
{text}
"""

    # Retry loop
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

    # Parsing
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

            if confidence < 0.5:
                continue

            vague = {"he", "she", "it", "they", "this", "that", "these",
                     "those", "we", "i", "him", "her", "them", "his", "its"}

            if entity1.lower() in vague or entity2.lower() in vague:
                continue

            bad_suffixes = ["'s brain", "'s body", "'s work", "'s research",
                            "'s study", "'s paper", "'s mind"]

            skip = False
            for suffix in bad_suffixes:
                if entity1.lower().endswith(suffix) or entity2.lower().endswith(suffix):
                    skip = True
                    break

            if skip:
                continue

            if len(entity1) < 2 or len(entity2) < 2:
                continue

            if entity1 and relation and entity2:
                triples.append({
                    "entity1": entity1,
                    "relation": relation,
                    "entity2": entity2,
                    "confidence": confidence,
                    "domain": domain,
                })

    return triples