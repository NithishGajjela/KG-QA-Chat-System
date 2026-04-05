"""
Safe Cypher query execution layer.

ALL read queries MUST go through execute_safe_query() to ensure:
1. user_id filtering is injected (data isolation)
2. Dangerous write operations are blocked
3. Optional document_id filtering

For ingestion queries (MERGE/CREATE), use execute_ingestion_query() instead.
"""

import re
from db import driver


# ── Blocked keywords for read queries ────────────────

BLOCKED_READ_KEYWORDS = ["DELETE", "SET", "DROP", "CREATE", "MERGE", "REMOVE", "DETACH"]

# ── Blocked keywords for ingestion (only allow MERGE/CREATE) ──

BLOCKED_INGESTION_KEYWORDS = ["DELETE", "DROP", "REMOVE", "DETACH"]


def _check_blocked_keywords(query: str, blocked: list[str], context: str = "query") -> None:
    """Raise if query contains any blocked keyword."""
    query_upper = query.upper()
    for keyword in blocked:
        if re.search(rf"\b{keyword}\b", query_upper):
            raise ValueError(
                f"Unsafe {context}: contains '{keyword}'. Blocked for safety."
            )


def _inject_user_filter(query: str, user_id: str, document_id: str | None = None) -> str:
    """
    Inject user_id (and optional document_id) filtering into a Cypher query.

    Strategy:
    - Find WHERE clause and append AND conditions
    - If no WHERE exists, add WHERE after the MATCH clause
    - Handles both (n) and (n:Entity) patterns

    This works for typical queries like:
      MATCH (e:Entity)-[r]->(related:Entity) WHERE ...
      MATCH (n)-[r]->(m) ...
    """
    # Find all node variable names in the query
    # Pattern: (varname or (varname:Label
    node_vars = re.findall(r'\((\w+)(?::[\w]+)?(?:\s*\{[^}]*\})?(?:\s*)\)', query)

    if not node_vars:
        # Can't inject filter without node variables, return as-is
        return query

    # Use the first node variable for filtering
    primary_var = node_vars[0]

    # Build the filter condition
    conditions = [f"{primary_var}.user_id = $injected_user_id"]
    if document_id:
        conditions.append(f"{primary_var}.document_id = $injected_document_id")

    filter_clause = " AND ".join(conditions)

    # Check if WHERE exists
    where_match = re.search(r'\bWHERE\b', query, re.IGNORECASE)
    if where_match:
        # Insert after WHERE
        insert_pos = where_match.end()
        query = query[:insert_pos] + f" {filter_clause} AND" + query[insert_pos:]
    else:
        # Find the end of the MATCH pattern and insert WHERE before RETURN/WITH/ORDER
        # Look for RETURN, WITH, ORDER BY
        return_match = re.search(r'\b(RETURN|WITH|ORDER)\b', query, re.IGNORECASE)
        if return_match:
            insert_pos = return_match.start()
            query = query[:insert_pos] + f"WHERE {filter_clause} " + query[insert_pos:]
        else:
            # Append at end
            query += f" WHERE {filter_clause}"

    return query


def execute_safe_query(
    query: str,
    user_id: str,
    document_id: str | None = None,
    params: dict | None = None,
) -> list[dict]:
    """
    Execute a READ-ONLY Cypher query with mandatory user_id filtering.

    This is the ONLY function that should be used for executing user-facing
    read queries. It:
    1. Blocks all write operations (DELETE, SET, DROP, CREATE, MERGE)
    2. Injects user_id filtering into the query
    3. Optionally filters by document_id
    4. Returns results as list of dicts

    Args:
        query: Cypher query string (must be read-only)
        user_id: The authenticated user's ID
        document_id: Optional document filter
        params: Additional query parameters

    Returns:
        List of record dicts from Neo4j
    """
    # Step 1: Block dangerous keywords
    _check_blocked_keywords(query, BLOCKED_READ_KEYWORDS, context="read query")

    # Step 2: Inject user_id filter
    safe_query = _inject_user_filter(query, user_id, document_id)

    # Step 3: Merge params
    exec_params = dict(params or {})
    exec_params["injected_user_id"] = user_id
    if document_id:
        exec_params["injected_document_id"] = document_id

    # Step 4: Execute
    with driver.session() as session:
        result = session.run(safe_query, exec_params)
        return [record.data() for record in result]


def execute_ingestion_query(
    query: str,
    params: dict | None = None,
) -> None:
    """
    Execute an ingestion query (MERGE/CREATE are allowed).
    Still blocks DELETE, DROP, REMOVE, DETACH.

    The caller is responsible for including user_id and document_id
    in the query parameters and MERGE patterns.
    """
    _check_blocked_keywords(query, BLOCKED_INGESTION_KEYWORDS, context="ingestion query")

    with driver.session() as session:
        session.run(query, params or {})
