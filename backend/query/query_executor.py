# backend/query/query_executor.py

"""
PURPOSE:
Executes user queries using a hybrid pipeline:
1. Normalize query
2. Anchor entities using Neo4j data
3. Generate & validate Cypher query
4. Execute graph query
5. Fallback to vector search or LLM if needed
"""

import concurrent.futures

from query.cypher_generator import generate_cypher
from query.cypher_validator import validate_cypher
from query.query_normalizer import normalize_query, get_entity_search_terms
from auth.safe_query import execute_safe_query
from utils.retry_logic import retry_with_backoff
from db import get_session


# ----------------------------------------
# Cross-document query detection keywords
# ----------------------------------------
_CROSS_DOC_TRIGGERS = [
    "across", "all documents", "both", "compare documents",
    "multiple", "all my", "every document", "common", "shared",
]


# --------------------------------------------------
# Fetch stored entity names from Neo4j
# --------------------------------------------------
def _fetch_stored_entity_names(user_id: str, limit: int = 200) -> list[str]:
    """
    Fetches existing entity names for a user from the graph.

    Used to:
    - Prevent hallucinated entities
    - Ensure queries match actual stored data
    """
    try:
        with get_session() as session:
            result = session.run(
                "MATCH (e:Entity) "
                "WHERE e.user_id = $user_id "
                "RETURN e.name AS name "
                "LIMIT $limit",
                user_id=user_id,
                limit=limit
            )
            return [r["name"] for r in result if r["name"]]
    except Exception:
        return []


# --------------------------------------------------
# Main execution function
# --------------------------------------------------
def execute_question(
    question: str,
    user_id: str = "dev_user",
    document_id: str | None = None,
    domain: str = "general",
) -> dict:
    """
    End-to-end execution pipeline for a user query.
    """

    # Detect cross-document intent
    effective_document_id = (
        None if any(t in question.lower() for t in _CROSS_DOC_TRIGGERS)
        else document_id
    )

    # ----------------------------------------
    # Core execution logic (wrapped with retry)
    # ----------------------------------------
    def _try_execute(q: str) -> dict:

        # ----------------------------------------
        # Step 1 & 2: Run in parallel
        # ----------------------------------------
        # - Query normalization (LLM)
        # - Fetch stored entities (DB)
        # These are independent → reduces latency
        with concurrent.futures.ThreadPoolExecutor(max_workers=2) as executor:
            normalize_future = executor.submit(normalize_query, q)
            entities_future = executor.submit(_fetch_stored_entity_names, user_id)

            normalized_q = normalize_future.result()
            stored_entities = entities_future.result()

        # ----------------------------------------
        # Step 3: Entity anchoring (fast, local)
        # ----------------------------------------
        entity_terms = get_entity_search_terms(
            normalized_q,
            stored_entities
        )

        # ----------------------------------------
        # Step 4: Generate + validate Cypher
        # ----------------------------------------
        cypher = generate_cypher(
            normalized_q,
            domain=domain,
            entity_terms=entity_terms,
        )
        cypher = validate_cypher(cypher)

        # ----------------------------------------
        # Step 5: Execute graph query
        # ----------------------------------------
        data = execute_safe_query(
            cypher,
            user_id=user_id,
            document_id=effective_document_id,
        )

        # ----------------------------------------
        # If graph returns results → return
        # ----------------------------------------
        if data:
            return {
                "results": data,
                "cypher": cypher,
                "fallback_chunks": [],
                "used_fallback": False,
                "normalized_query": normalized_q,
            }

        # ----------------------------------------
        # Step 6: Vector search fallback
        # ----------------------------------------
        try:
            from vector_store.vector_search import vector_search

            vector_chunks = vector_search(
                normalized_q,
                top_k=5,
                user_id=user_id
            ) or []

        except ImportError:
            vector_chunks = []

        # ----------------------------------------
        # Step 7: LLM fallback (last resort)
        # ----------------------------------------
        if not vector_chunks:
            vector_chunks = _llm_fallback(normalized_q)

        return {
            "results": [],
            "cypher": cypher,
            "fallback_chunks": vector_chunks,
            "used_fallback": True,
            "normalized_query": normalized_q,
        }

    # Retry wrapper for robustness
    return retry_with_backoff(_try_execute, question)


# --------------------------------------------------
# Final fallback: LLM
# --------------------------------------------------
def _llm_fallback(question: str) -> list[str]:
    """
    Generates answer using LLM when:
    - No graph results
    - No vector results

    Response is explicitly marked as general knowledge.
    """
    try:
        from google import genai
        from config import GEMINI_API_KEY, MODEL_NAME

        client = genai.Client(api_key=GEMINI_API_KEY)

        response = client.models.generate_content(
            model=MODEL_NAME,
            contents=(
                "Answer this question briefly from general knowledge.\n"
                "Prefix your answer with:\n"
                "'[General knowledge — not from your documents]: '\n\n"
                f"Question: {question}"
            )
        )

        text = response.text.strip() if response.text else ""
        return [text] if text else []

    except Exception:
        return []