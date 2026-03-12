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
- Use ONLY MATCH, RETURN, WHERE, WITH, ORDER BY, LIMIT
- Do NOT use DELETE, CREATE, SET, REMOVE, DROP, MERGE, DETACH
- Do NOT use EXISTS subqueries under any circumstances
- Do NOT use nested MATCH inside WHERE clauses
- Entity names are stored in lowercase — always use toLower() when matching
- Always use CONTAINS for name matching, never exact equality on names
- ALWAYS fetch relationships and connected nodes, not just the entity itself
- Default LIMIT is 25 unless question asks for specific number

QUESTION TYPE RULES:

Rule 1 — Questions involving a year or date:
- Do NOT filter by year in WHERE clause
- Fetch ALL relations for that entity and let results show the year
- BAD:  WHERE related.name CONTAINS '1905'
- GOOD: Fetch all PUBLISHED/DEVELOPED/DISCOVERED relations and return all

Rule 2 — Questions asking how many or count:
- Do NOT use COUNT() — returns a meaningless number
- Use regular MATCH and return actual entity names instead
- BAD:  RETURN count(child)
- GOOD: RETURN e.name, type(r) AS relation, related.name AS related_entity

Rule 3 — Questions about a person (who is, tell me about):
- Return ALL relationships of that entity up to LIMIT 25
- Use CONTAINS on the name, not exact match

Rule 4 — Questions about location:
- Use relation types: BORN_IN, GREW_UP_IN, LIVED_IN, MOVED_TO, WORKED_AT, DIED_IN

Rule 5 — Questions about awards:
- Use relation types: WON, AWARDED, RECEIVED, NOMINATED_FOR

Rule 6 — Questions about work/publications:
- Use relation types: PUBLISHED, DEVELOPED, DISCOVERED, CREATED, INVENTED, WORKED_ON

EXAMPLES:

Q: What did Einstein publish in 1905?
A: MATCH (e:Entity)-[r]->(related:Entity) WHERE toLower(e.name) CONTAINS 'einstein' AND type(r) IN ['PUBLISHED', 'PUBLISHED_IN', 'DISCOVERED', 'DEVELOPED'] RETURN e.name, type(r) AS relation, related.name AS related_entity LIMIT 25

Q: How many children did Einstein have?
A: MATCH (e:Entity)-[r]->(related:Entity) WHERE toLower(e.name) CONTAINS 'einstein' AND type(r) IN ['HAD', 'HAD_CHILD', 'PARENT_OF'] RETURN e.name, type(r) AS relation, related.name AS related_entity

Q: Who was Albert Einstein?
A: MATCH (e:Entity)-[r]->(related:Entity) WHERE toLower(e.name) CONTAINS 'einstein' RETURN e.name, type(r) AS relation, related.name AS related_entity LIMIT 25

Q: Where was Einstein born?
A: MATCH (e:Entity)-[r]->(related:Entity) WHERE toLower(e.name) CONTAINS 'einstein' AND type(r) IN ['BORN_IN', 'BORN_ON', 'BIRTHPLACE'] RETURN e.name, type(r) AS relation, related.name AS related_entity

Q: What award did Einstein win?
A: MATCH (e:Entity)-[r]->(related:Entity) WHERE toLower(e.name) CONTAINS 'einstein' AND type(r) IN ['WON', 'AWARDED', 'RECEIVED'] RETURN e.name, type(r) AS relation, related.name AS related_entity

Q: Who did Einstein marry?
A: MATCH (e:Entity)-[r]->(related:Entity) WHERE toLower(e.name) CONTAINS 'einstein' AND type(r) IN ['MARRIED', 'SPOUSE_OF'] RETURN e.name, type(r) AS relation, related.name AS related_entity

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