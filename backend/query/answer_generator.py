import time
from google import genai
from config import GEMINI_API_KEY, MODEL_NAME

client = genai.Client(api_key=GEMINI_API_KEY)


def generate_answer(
    question: str,
    results: list[dict],
    fallback_chunks: list[str] = None,
    used_fallback: bool = False,
    max_retries: int = 3,
) -> str:
    """
    Generate a natural language answer.

    - If graph results are present (used_fallback=False) use them as context.
    - If fallback was used and chunks are available, answer from those chunks.
    - If fallback was used but no chunks exist, return the "could not find" message.
    """
    if fallback_chunks is None:
        fallback_chunks = []

    if used_fallback:
        if fallback_chunks:
            chunks_text = "\n\n".join(fallback_chunks)
            prompt = f"""You are a helpful assistant answering questions from document text.

Question: {question}

Document Text:
{chunks_text}

Instructions:
- Answer the question using the document text above
- Write a clear, natural paragraph answer
- Include specific facts, dates, and names from the text
- If the text does not contain the answer, say "I could not find relevant information in the provided documents."
- Do NOT say "based on the document" or "according to the text" — just answer directly
"""
        else:
            return "I could not find relevant information in the knowledge graph."
    else:
        if not results:
            return "I could not find relevant information in the knowledge graph."

        # Format results into readable text
        facts = []
        for row in results:
            entity = row.get("e.name", row.get("e", {}).get("name", ""))
            relation = row.get("relation", "")
            related = row.get("related_entity", row.get("related", {}).get("name", ""))
            if entity and relation and related:
                # Convert relation format: WAS_BORN_IN → was born in
                relation_readable = relation.replace("_", " ").lower()
                facts.append(f"- {entity} {relation_readable} {related}")

        if not facts:
            return "I could not find relevant information in the knowledge graph."

        facts_text = "\n".join(facts)

        prompt = f"""You are a helpful assistant answering questions using knowledge graph data.

Question: {question}

Knowledge Graph Facts:
{facts_text}

Instructions:
- Write a clear, natural paragraph answer using the facts above
- Include specific details like dates, places, and names
- Combine related facts into flowing sentences
- Do NOT say "based on the graph" or "according to the data" — just answer directly
- Do NOT make up information not present in the facts
- If the facts genuinely don't answer the question, say "I could not find relevant information in the knowledge graph."
"""

    for attempt in range(max_retries):
        try:
            response = client.models.generate_content(
                model=MODEL_NAME,
                contents=prompt,
            )
            return response.text or "Unable to generate an answer."
        except Exception as e:
            if "429" in str(e) and attempt < max_retries - 1:
                wait_time = (attempt + 1) * 15
                print(f"Rate limited. Waiting {wait_time}s before retry...")
                time.sleep(wait_time)
            else:
                raise

    return "Unable to generate an answer due to rate limits. Please try again."