import re
import time
from google import genai
from config import GEMINI_API_KEY, MODEL_NAME
from query.schema_inspector import get_schema
from utils.ontology_loader import load_ontology

client = genai.Client(api_key=GEMINI_API_KEY)


INTENT_RULES: dict[str, dict] = {
    "definition": {
        "triggers": ["what is", "define ", "explain ", "what are ", "meaning of"],
        "relations": [
            "IS_DEFINED_AS", "IS_A", "ALSO_CALLED", "IS", "INVOLVES", "USES",
            "SUPPORTS", "DELIVERS", "PROVISIONS", "HAS_GOAL", "ENABLES",
            "PROVIDES", "MOVES_PROCESSES_TO", "RESULTS_IN", "RUNS", "BUILDS",
            "REDUCES", "REQUIRES", "RELIES_ON", "ACTS_AS", "EXTENDS_TO", "ALLOWS",
        ],
        "limit": 15,
        "description": "definition / explanation",
    },
    "goal": {
        "triggers": ["goal of", "purpose of", "why is", "why use", "why was"],
        "relations": ["HAS_GOAL", "AIMS_TO", "RESULTS_IN", "HAS_PURPOSE"],
        "limit": 10,
        "description": "goal / purpose",
    },
    "advantage": {
        "triggers": ["advantage", "benefit", "pros of", "strength of"],
        "relations": ["HAS_ADVANTAGE", "HAS_BENEFIT", "PROVIDES", "ENABLES", "SUPPORTS"],
        "limit": 10,
        "description": "advantages / benefits",
    },
    "mechanism": {
        "triggers": ["how does", "how is", "how do", "how are", "how was", "implemented"],
        "relations": ["USES", "CONSISTS_OF", "INVOLVES", "RELIES_ON", "IS_BASED_ON", "OPERATES_VIA"],
        "limit": 10,
        "description": "mechanism / implementation",
    },
    "services": {
        "triggers": ["what does", "what do", "what service", "what does it offer", "what does it provide"],
        "relations": ["PROVIDES", "PROVIDES_ACCESS_TO", "OFFERS", "DELIVERS", "SUPPORTS"],
        "limit": 10,
        "description": "services / offerings",
    },
    "features": {
        "triggers": ["feature", "characteristic", "property", "attribute", "capability"],
        "relations": ["HAS_FEATURE", "HAS_CHARACTERISTIC", "IS_DEFINED_AS", "IS_A", "HAS_ADVANTAGE"],
        "limit": 10,
        "description": "features / characteristics",
    },
    "comparison": {
        "triggers": ["difference between", "compare", "contrast", "versus", " vs ", "vs."],
        "relations": [],
        "limit": 25,
        "description": "comparison",
    },
    "types": {
        "triggers": ["types of", "kinds of", "categories of", "list ", "paradigm", "what are the "],
        "relations": ["INCLUDES", "IS_A", "HAS_TYPE", "IS_TYPE_OF"],
        "limit": 25,
        "description": "types / categories",
    },
    "usage": {
        "triggers": ["what does it use", "what does x use", "what does x need", "uses what", "needs what", "requires what"],
        "relations": ["USES", "REQUIRES", "NEEDS", "DEPENDS_ON", "RELIES_ON", "EMPLOYS"],
        "limit": 10,
        "description": "usage / dependencies",
    },
    "temporal": {
        "triggers": ["when was", "what year", "in which year", "when did", "when were"],
        "relations": ["PUBLISHED", "DEVELOPED", "DISCOVERED", "CREATED"],
        "limit": 10,
        "description": "temporal / dates",
    },
    "count": {
        "triggers": ["how many", "count of", "number of"],
        "relations": [],
        "limit": 25,
        "description": "count / enumeration",
    },
    "broad": {
        "triggers": ["tell me about", "who is", "about "],
        "relations": [],
        "limit": 25,
        "description": "broad overview",
    },
}


def detect_intent(question: str) -> str:
    q = question.lower().strip()

    priority_order = [
        "comparison", "goal", "advantage", "mechanism", "features",
        "services", "types", "usage", "temporal", "count",
        "definition", "broad",
    ]

    for intent_key in priority_order:
        for trigger in INTENT_RULES[intent_key]["triggers"]:
            if trigger in q:
                return intent_key

    return "broad"


def build_relation_filter(relations: list[str], domain: str) -> str:
    if not relations:
        return ""

    domain_relations = [r.upper() for r in load_ontology(domain)]
    merged = list(dict.fromkeys(relations + domain_relations))

    rel_list = ", ".join(f"'{r}'" for r in merged)
    return f"AND type(r) IN [{rel_list}]"


def generate_cypher(
    question: str,
    domain: str = "general",
    entity_terms: list[str] | None = None,
    max_retries: int = 3,
) -> str:

    schema = get_schema()
    intent = detect_intent(question)
    rule = INTENT_RULES[intent]
    rel_filter = build_relation_filter(rule["relations"], domain)
    limit = rule["limit"]

    # FIXED: entity_terms properly injected into prompt
    entity_hint = ""
    if entity_terms:
        if len(entity_terms) == 1:
            term = entity_terms[0]
            entity_hint = (
                f"\nThe main entity to search for is: '{term}'. "
                f"Use: toLower(e.name) CONTAINS '{term}'"
            )
        else:
            or_parts = " OR ".join(
                f"toLower(e.name) CONTAINS '{t}'" for t in entity_terms
            )
            entity_hint = (
                f"\nSearch for any of these entity names present in the graph: {entity_terms}. "
                f"Use WHERE: ({or_parts})"
            )

    if rel_filter:
        intent_hint = (
            f"This question is about '{rule['description']}'. "
            f"Use this relation filter in WHERE: {rel_filter}. "
            f"LIMIT {limit}.{entity_hint}"
        )
    else:
        intent_hint = (
            f"This is a '{rule['description']}' query. "
            f"Do NOT filter by relation type. "
            f"LIMIT {limit}.{entity_hint}"
        )

    prompt = f"""You are a Neo4j Cypher query expert.
Generate a READ-ONLY Cypher query.

Graph Schema:
- Node Labels: {schema['nodes']}
- Relationship Types: {schema['relationships']}
- Model: (:Entity {{name}})-[:RELATION]->(:Entity {{name}})
- Sample Entities: {schema['sample_entities']}

INTENT GUIDANCE:
{intent_hint}

STRICT RULES:
- Use MATCH, WHERE, RETURN, ORDER BY, LIMIT only
- NEVER use CREATE, DELETE, MERGE, SET
- ALWAYS use toLower() + CONTAINS
- ALWAYS fetch relationships

Question: {question}
"""

    for attempt in range(max_retries):
        try:
            response = client.models.generate_content(
                model=MODEL_NAME,
                contents=prompt,
            )
            cypher = response.text or ""
            break
        except Exception as e:
            if "429" in str(e) and attempt < max_retries - 1:
                time.sleep((attempt + 1) * 15)
            else:
                raise
    else:
        return ""

    cypher = cypher.strip()
    cypher = re.sub(r"^```(?:cypher)?\s*\n?", "", cypher)
    cypher = re.sub(r"\n?```\s*$", "", cypher)

    if "EXISTS" in cypher:
        cypher = re.sub(r"AND\s+EXISTS\s*\{[^}]*\}", "", cypher)

    return cypher.strip()