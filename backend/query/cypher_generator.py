import re
import time
from google import genai
from config import GEMINI_API_KEY, MODEL_NAME
from query.schema_inspector import get_schema

# <<< NEW >>> — consistent with triple_extractor.py and entity_normalizer.py
from utils.ontology_loader import load_ontology

client = genai.Client(api_key=GEMINI_API_KEY)


# <<< NEW >>> ──────────────────────────────────────────────────────────────────
# The 12 intent rules that were hardcoded in the prompt, now as a data
# structure. Keys match the rule names; values are the relation lists.
# The prompt now only receives the ONE rule that matched — not all 12.
#
# "broad" is the fallback (Rule 9 — "tell me about X") — no filter applied.
# ──────────────────────────────────────────────────────────────────────────────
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
        "relations": [],          # empty = no type(r) filter, fetch everything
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
        "relations": [],          # empty = no type filter, return names not COUNT()
        "limit": 25,
        "description": "count / enumeration",
    },
    "broad": {
        "triggers": ["tell me about", "who is", "about "],
        "relations": [],          # empty = fetch everything
        "limit": 25,
        "description": "broad overview",
    },
}


def detect_intent(question: str) -> str:
    """
    Maps a natural language question to one of the INTENT_RULES keys.

    Scans trigger phrases in definition order — first match wins.
    Falls back to "broad" when nothing matches, which applies no
    relation filter (equivalent to Rule 9 in the original prompt).
    """
    q = question.lower().strip()

    # <<< NOTE >>> comparison checked before definition because
    # "what is the difference between X and Y" contains "what is"
    # — without this ordering it would wrongly match "definition".
    priority_order = [
        "comparison", "goal", "advantage", "mechanism", "features",
        "services", "types", "usage", "temporal", "count",
        "definition", "broad",
    ]

    for intent_key in priority_order:
        rule = INTENT_RULES[intent_key]
        for trigger in rule["triggers"]:
            if trigger in q:
                return intent_key

    return "broad"


def build_relation_filter(relations: list[str], domain: str) -> str:
    """
    Builds the type(r) IN [...] clause string for the Cypher WHERE block.

    Merges intent relations with domain-specific ontology relations so the
    query covers both generic and domain-specific edge types.
    Returns an empty string when no filtering should be applied (comparison,
    broad overview, count questions).
    """
    if not relations:
        return ""

    # merge with domain ontology — converts ontology snake_case to UPPER_CASE
    # to match the relation naming convention used in the graph
    domain_relations = [r.upper() for r in load_ontology(domain)]
    merged = list(dict.fromkeys(relations + domain_relations))  # dedup, preserve order

    rel_list = ", ".join(f"'{r}'" for r in merged)
    return f"AND type(r) IN [{rel_list}]"
# <<< END NEW >>> ──────────────────────────────────────────────────────────────


# <<< MODIFIED >>> — added `domain` parameter; prompt trimmed to intent-specific
#                   hint only; all other logic (retry, strip, safety) unchanged
def generate_cypher(question: str, domain: str = "general", max_retries: int = 3) -> str:
    """
    Use LLM to generate a Cypher query from a natural language question.
    Provides graph schema and sample entities as context.

    NEW: domain-aware intent detection injects only the relevant relation
    filter into the prompt instead of all 12 rules.
    """
    schema = get_schema()

    # <<< NEW >>> resolve intent and build the focused hint
    intent     = detect_intent(question)
    rule       = INTENT_RULES[intent]
    rel_filter = build_relation_filter(rule["relations"], domain)
    limit      = rule["limit"]

    # Plain-English hint shown to the LLM — one line, intent-specific
    if rel_filter:
        intent_hint = (
            f"This question is about '{rule['description']}'. "
            f"Use this relation filter in your WHERE clause: {rel_filter}. "
            f"LIMIT {limit}."
        )
    else:
        # comparison / broad / count — no filter, just a limit reminder
        intent_hint = (
            f"This question is a '{rule['description']}' query. "
            f"Do NOT filter by relation type — fetch all relations. "
            f"LIMIT {limit}."
        )
    # <<< END NEW >>>

    # <<< MODIFIED >>> prompt — replaced the 12-rule block with {intent_hint}.
    #                  Everything else (schema block, STRICT rules, EXAMPLES,
    #                  operator precedence warning) is IDENTICAL to your original.
    prompt = f"""You are a Neo4j Cypher query expert.
Generate a READ-ONLY Cypher query to answer the user's question.

Graph Schema:
- Node Labels: {schema['nodes']}
- Relationship Types: {schema['relationships']}
- Graph Model: (:Entity {{name}}) -[:RELATION]-> (:Entity {{name}})
- Sample Entity Names: {schema['sample_entities']}

INTENT GUIDANCE:
{intent_hint}

STRICT Rules:
- Use ONLY MATCH, RETURN, WHERE, WITH, ORDER BY, LIMIT, OPTIONAL MATCH
- Do NOT use DELETE, CREATE, SET, REMOVE, DROP, MERGE, DETACH
- Do NOT use EXISTS subqueries under any circumstances
- Do NOT use nested MATCH inside WHERE clauses
- Entity names are stored in lowercase — always use toLower() when matching
- Always use CONTAINS for name matching, never exact equality on names
- ALWAYS fetch relationships and connected nodes, not just the entity itself
- Default LIMIT is 25 unless question asks for specific number

OPERATOR PRECEDENCE RULE (CRITICAL):
- AND has higher precedence than OR in Cypher
- ALWAYS wrap OR conditions in parentheses
- BAD:  WHERE toLower(e.name) CONTAINS 'grid' OR toLower(e.name) CONTAINS 'cloud' AND type(r) IN [...]
- GOOD: WHERE (toLower(e.name) CONTAINS 'grid' OR toLower(e.name) CONTAINS 'cloud') AND type(r) IN [...]

EXAMPLES:

Q: What is edge computing?
A: MATCH (e:Entity)-[r]->(related:Entity) WHERE toLower(e.name) CONTAINS 'edge computing' AND type(r) IN ['IS_DEFINED_AS', 'IS_A', 'ALSO_CALLED', 'IS', 'INVOLVES', 'USES', 'HAS_GOAL', 'ENABLES', 'PROVIDES', 'DELIVERS', 'SUPPORTS', 'PROVISIONS', 'MOVES_PROCESSES_TO', 'RESULTS_IN', 'RUNS', 'BUILDS', 'REDUCES'] RETURN e.name, type(r) AS relation, related.name AS related_entity LIMIT 15

Q: What is the goal of fog computing?
A: MATCH (e:Entity)-[r]->(related:Entity) WHERE toLower(e.name) CONTAINS 'fog computing' AND type(r) IN ['HAS_GOAL', 'AIMS_TO', 'RESULTS_IN', 'HAS_PURPOSE'] RETURN e.name, type(r) AS relation, related.name AS related_entity LIMIT 10

Q: What are the advantages of distributed computing?
A: MATCH (e:Entity)-[r]->(related:Entity) WHERE toLower(e.name) CONTAINS 'distributed computing' AND type(r) IN ['HAS_ADVANTAGE', 'HAS_BENEFIT', 'PROVIDES', 'ENABLES', 'SUPPORTS'] RETURN e.name, type(r) AS relation, related.name AS related_entity LIMIT 10

Q: How does cluster computing work?
A: MATCH (e:Entity)-[r]->(related:Entity) WHERE toLower(e.name) CONTAINS 'cluster computing' AND type(r) IN ['USES', 'CONSISTS_OF', 'INVOLVES', 'RELIES_ON', 'IS_BASED_ON'] RETURN e.name, type(r) AS relation, related.name AS related_entity LIMIT 10

Q: What are computing paradigms?
A: MATCH (e:Entity)-[r]->(related:Entity) WHERE (toLower(e.name) CONTAINS 'computing paradigm' OR toLower(e.name) CONTAINS 'high-performance computing' OR toLower(e.name) CONTAINS 'high performance computing') AND type(r) IN ['INCLUDES', 'IS_A', 'HAS_TYPE'] RETURN e.name, type(r) AS relation, related.name AS related_entity LIMIT 25

Q: What is the difference between grid and cloud computing?
A: MATCH (e:Entity)-[r]->(related:Entity) WHERE (toLower(e.name) CONTAINS 'grid computing' OR toLower(e.name) CONTAINS 'cloud computing') RETURN e.name, type(r) AS relation, related.name AS related_entity LIMIT 25

Q: What does grid computing provide?
A: MATCH (e:Entity)-[r]->(related:Entity) WHERE toLower(e.name) CONTAINS 'grid computing' AND type(r) IN ['PROVIDES', 'PROVIDES_ACCESS_TO', 'OFFERS', 'DELIVERS', 'SUPPORTS'] RETURN e.name, type(r) AS relation, related.name AS related_entity LIMIT 10

Q: Tell me about Albert Einstein?
A: MATCH (e:Entity)-[r]->(related:Entity) WHERE toLower(e.name) CONTAINS 'einstein' RETURN e.name, type(r) AS relation, related.name AS related_entity LIMIT 25

Q: What are the characteristics of cloud computing?
A: MATCH (e:Entity)-[r]->(related:Entity) WHERE toLower(e.name) CONTAINS 'cloud computing' AND type(r) IN ['HAS_FEATURE', 'HAS_CHARACTERISTIC', 'IS_DEFINED_AS', 'IS_A', 'HAS_ADVANTAGE'] RETURN e.name, type(r) AS relation, related.name AS related_entity LIMIT 10

Return ONLY the Cypher query. No explanation. No markdown. No code fences.

Question: {question}
"""

    # ── UNCHANGED — retry loop ─────────────────────────────────────────────────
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
                wait_time = (attempt + 1) * 15
                print(f"Rate limited. Waiting {wait_time}s before retry...")
                time.sleep(wait_time)
            else:
                raise
    else:
        return ""

    # Strip markdown code fences if present
    cypher = cypher.strip()
    cypher = re.sub(r"^```(?:cypher)?\s*\n?", "", cypher)
    cypher = re.sub(r"\n?```\s*$", "", cypher)
    cypher = cypher.strip()

    # Safety: strip any EXISTS subqueries that may break Neo4j
    if "EXISTS" in cypher:
        cypher = re.sub(r"AND\s+EXISTS\s*\{[^}]*\}", "", cypher)
        cypher = cypher.strip()
    # ── END UNCHANGED ──────────────────────────────────────────────────────────

    return cypher