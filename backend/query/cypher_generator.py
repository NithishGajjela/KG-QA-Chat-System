import re
import time
from google import genai
from config import GEMINI_API_KEY, MODEL_NAME
from query.schema_inspector import get_schema

client = genai.Client(api_key=GEMINI_API_KEY)


def generate_cypher(question: str, max_retries: int = 3) -> str:
    """
    Use LLM to generate a Cypher query from a natural language question.
    Provides graph schema and sample entities as context.
    """
    schema = get_schema()

    prompt = f"""You are a Neo4j Cypher query expert.
Generate a READ-ONLY Cypher query to answer the user's question.

Graph Schema:
- Node Labels: {schema['nodes']}
- Relationship Types: {schema['relationships']}
- Graph Model: (:Entity {{name}}) -[:RELATION]-> (:Entity {{name}})
- Sample Entity Names: {schema['sample_entities']}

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

QUESTION INTENT RULES — match the Cypher to EXACTLY what was asked:

Rule 1 — "What is X?" or "Define X" or "Explain X":
- Fetch: IS_DEFINED_AS, IS_A, ALSO_CALLED, IS, INVOLVES, USES, SUPPORTS, DELIVERS, PROVISIONS, HAS_GOAL, ENABLES, PROVIDES, MOVES_PROCESSES_TO, RESULTS_IN, RUNS, BUILDS, REDUCES, REQUIRES, RELIES_ON, ACTS_AS, EXTENDS_TO, ALLOWS
- Fetch enough to give a complete definition — not just IS_A
- Example: MATCH (e:Entity)-[r]->(related:Entity) WHERE toLower(e.name) CONTAINS 'x' AND type(r) IN ['IS_DEFINED_AS', 'IS_A', 'ALSO_CALLED', 'IS', 'INVOLVES', 'USES', 'SUPPORTS', 'DELIVERS', 'PROVISIONS', 'HAS_GOAL', 'ENABLES', 'PROVIDES', 'MOVES_PROCESSES_TO', 'RESULTS_IN', 'RUNS', 'BUILDS', 'REDUCES', 'REQUIRES', 'RELIES_ON', 'ACTS_AS', 'EXTENDS_TO', 'ALLOWS'] RETURN e.name, type(r) AS relation, related.name AS related_entity LIMIT 15

Rule 2 — "What is the goal of X?" or "Why is X used?":
- Fetch only: HAS_GOAL, AIMS_TO, RESULTS_IN, HAS_PURPOSE
- Example: AND type(r) IN ['HAS_GOAL', 'AIMS_TO', 'RESULTS_IN', 'HAS_PURPOSE']

Rule 3 — "What are the advantages/benefits of X?":
- Fetch only: HAS_ADVANTAGE, HAS_BENEFIT, PROVIDES, ENABLES, SUPPORTS
- Example: AND type(r) IN ['HAS_ADVANTAGE', 'HAS_BENEFIT', 'PROVIDES', 'ENABLES']

Rule 4 — "How does X work?" or "How is X implemented?":
- Fetch only: USES, CONSISTS_OF, INVOLVES, RELIES_ON, IS_BASED_ON, OPERATES_VIA
- Example: AND type(r) IN ['USES', 'CONSISTS_OF', 'INVOLVES', 'RELIES_ON']

Rule 5 — "What does X provide?" or "What services does X offer?":
- Fetch only: PROVIDES, PROVIDES_ACCESS_TO, OFFERS, DELIVERS, SUPPORTS
- Example: AND type(r) IN ['PROVIDES', 'PROVIDES_ACCESS_TO', 'OFFERS', 'DELIVERS']

Rule 6 — "What are the features/characteristics of X?":
- Fetch only: HAS_FEATURE, HAS_CHARACTERISTIC, IS_DEFINED_AS, IS_A, HAS_ADVANTAGE
- Example: AND type(r) IN ['HAS_FEATURE', 'HAS_CHARACTERISTIC', 'IS_DEFINED_AS']

Rule 7 — "What is the difference between X and Y?" or "Compare X and Y":
- Fetch ALL relations for BOTH entities — comparison needs full picture
- Use parentheses around OR: WHERE (... CONTAINS 'x' OR ... CONTAINS 'y')
- No type filter — fetch everything for both

Rule 8 — "What are the types of X?" or "What are X paradigms?" or "List X":
- Fetch only: INCLUDES, IS_A, HAS_TYPE, IS_TYPE_OF
- Example: AND type(r) IN ['INCLUDES', 'IS_A', 'HAS_TYPE', 'IS_TYPE_OF']

Rule 9 — "Tell me about X" or "Who is X" (broad overview):
- Fetch ALL relations — this is the only case where no type filter is used
- LIMIT 25

Rule 10 — "What does X use?" or "What does X need?":
- Fetch only: USES, REQUIRES, NEEDS, DEPENDS_ON, RELIES_ON, EMPLOYS
- Example: AND type(r) IN ['USES', 'REQUIRES', 'NEEDS', 'RELIES_ON']

Rule 11 — Questions involving a year or date:
- Do NOT filter by year in WHERE clause
- Fetch PUBLISHED, DEVELOPED, DISCOVERED, CREATED relations

Rule 12 — Questions asking how many or count:
- Do NOT use COUNT() — return actual entity names instead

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

    return cypher