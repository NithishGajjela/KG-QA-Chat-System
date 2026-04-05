from query.cypher_generator import generate_cypher
from query.cypher_validator import validate_cypher
from auth.safe_query import execute_safe_query
from utils.retry_logic import retry_with_backoff

# vector search will be imported lazily to avoid dependency if not installed

def execute_question(
    question: str,
    user_id: str = "dev_user",
    document_id: str | None = None,
) -> dict:
    """
    Generate Cypher, execute against graph with user isolation, and fallback
    to vector search if no graph results are found. Returns a dict containing:
      - results: list of records (empty if none or fallback used)
      - cypher: the generated query
      - fallback_chunks: list[str] of text chunks if fallback used
      - used_fallback: bool
    """

    def _try_execute(q: str) -> dict:
        cypher = generate_cypher(q)
        cypher = validate_cypher(cypher)

        # Use safe query wrapper — injects user_id filter and blocks writes
        data = execute_safe_query(
            cypher,
            user_id=user_id,
            document_id=document_id,
        )

        if data:
            return {
                "results": data,
                "cypher": cypher,
                "fallback_chunks": [],
                "used_fallback": False,
            }

        # no graph data, attempt vector fallback
        try:
            from vector_store.vector_search import vector_search
        except ImportError:
            vector_chunks = []
        else:
            vector_chunks = vector_search(
                question, top_k=3, user_id=user_id
            ) or []

        if vector_chunks:
            return {
                "results": [],
                "cypher": cypher,
                "fallback_chunks": vector_chunks,
                "used_fallback": True,
            }
        else:
            return {
                "results": [],
                "cypher": cypher,
                "fallback_chunks": [],
                "used_fallback": True,
            }

    return retry_with_backoff(_try_execute, question)
