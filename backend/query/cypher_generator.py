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
- Graph Model: (:Entity {{name}}) -[:RELATION {{type}}]-> (:Entity {{name}})
- Sample Entity Names: {schema['sample_entities']}

Rules:
- Use ONLY MATCH, RETURN, WHERE, WITH, ORDER BY, LIMIT
- Do NOT use DELETE, CREATE, SET, REMOVE, DROP, MERGE, DETACH
- Entity names are lowercase — use toLower() or match lowercase values
- Relationships have a "type" property that describes the relationship
- Return ONLY the Cypher query, no explanations or markdown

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

    return cypher
