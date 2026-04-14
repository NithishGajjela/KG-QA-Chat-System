from query.cypher_generator import generate_cypher
from query.cypher_validator import validate_cypher
from auth.safe_query import execute_safe_query
from utils.retry_logic import retry_with_backoff


# <<< NEW >>> Questions that should search ALL documents, not just one
_CROSS_DOC_TRIGGERS = [
    "across", "all documents", "both", "compare documents",
    "multiple", "all my", "every document", "common", "shared",
]

def _is_cross_document(question: str) -> bool:
    q = question.lower()
    return any(t in q for t in _CROSS_DOC_TRIGGERS)


def execute_question(
    question:    str,
    user_id:     str = "dev_user",
    document_id: str | None = None,
    domain:      str = "general",
) -> dict:
    """
    Generate Cypher, execute against graph, fallback to vector if empty.

    CHANGED: if question signals cross-document intent, document_id filter
    is dropped so the query spans all the user's documents.
    """

    # <<< NEW >>> override document_id scoping for cross-doc questions
    effective_document_id = (
        None if _is_cross_document(question) else document_id
    )

    def _try_execute(q: str) -> dict:
        cypher = generate_cypher(q, domain=domain)
        cypher = validate_cypher(cypher)

        data = execute_safe_query(
            cypher,
            user_id=user_id,
            document_id=effective_document_id,   # <<< CHANGED
        )

        if data:
            return {
                "results":         data,
                "cypher":          cypher,
                "fallback_chunks": [],
                "used_fallback":   False,
            }

        # ── UNCHANGED — vector fallback ────────────────────────────────────────
        try:
            from vector_store.vector_search import vector_search
        except ImportError:
            vector_chunks = []
        else:
            vector_chunks = vector_search(question, top_k=3, user_id=user_id) or []

        return {
            "results":         [],
            "cypher":          cypher,
            "fallback_chunks": vector_chunks,
            "used_fallback":   True,
        }

    return retry_with_backoff(_try_execute, question)