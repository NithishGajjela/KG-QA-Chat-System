import time
from typing import List, Dict, Optional
from google import genai
from config import GEMINI_API_KEY, MODEL_NAME

client = genai.Client(api_key=GEMINI_API_KEY)


def generate_answer(
    question: str,
    graph_data: List[Dict],
    fallback_chunks: Optional[List[str]] = None,
    used_fallback: bool = False,
) -> str:
    """
    Generate a natural language answer using knowledge graph data and/or document chunks.

    - Normalizes graph schema differences
    - Uses both graph and vector context when available
    - Avoids silent failures when data exists
    """

    if fallback_chunks is None:
        fallback_chunks = []

    # Normalize graph data fields
    normalized_graph = []
    for row in (graph_data or []):
        subject = (row.get("e.name") or row.get("entity") or "").strip()
        relation = (row.get("relation") or "").strip().replace("_", " ").lower()
        obj = (row.get("related_entity") or row.get("definition_detail") or "").strip()

        if subject and relation and obj:
            normalized_graph.append(f"{subject} {relation} {obj}")

    # Build context
    context_parts = []

    if normalized_graph:
        graph_str = "\n".join(f"- {fact}" for fact in normalized_graph[:20])
        context_parts.append(f"KNOWLEDGE GRAPH FACTS:\n{graph_str}")

    if fallback_chunks:
        chunk_str = "\n\n".join(str(c) for c in fallback_chunks[:2] if c)
        if chunk_str.strip():
            context_parts.append(f"DOCUMENT EXCERPTS:\n{chunk_str}")

    # No context available
    if not context_parts:
        return (
            "I could not find relevant information in the knowledge graph "
            "or document index for this question. Try rephrasing or upload "
            "a relevant document first."
        )

    combined_context = "\n\n".join(context_parts)
    source_label = "knowledge graph and document excerpts"

    # Generate answer
    prompt = f"""You are a precise question answering assistant for a knowledge graph system.

Answer the question using ONLY the information provided below.
Write in clear, complete sentences. Do NOT use bullet points.
Do NOT add information that is not present in the context.
If the context only partially answers the question, answer what you can and note what is missing.

Source ({source_label}):
{combined_context}

Question: {question}

Answer:"""

    for attempt in range(3):
        try:
            response = client.models.generate_content(
                model=MODEL_NAME,
                contents=prompt,
            )
            answer = response.text.strip() if response.text else ""
            if answer:
                return answer
        except Exception as e:
            if "429" in str(e) and attempt < 2:
                time.sleep((attempt + 1) * 10)
            else:
                break

    # Fallback using graph data if LLM fails
    if normalized_graph:
        facts = "; ".join(normalized_graph[:5])
        return f"Based on the knowledge graph: {facts}."

    return "The system encountered an error generating the answer. Please try again."