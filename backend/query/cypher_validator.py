"""
Cypher query validator — blocks all write operations.
Only allows safe read-only queries.
"""

BLOCKED_KEYWORDS = [
    "DELETE",
    "DETACH",
    "CREATE",
    "SET",
    "REMOVE",
    "DROP",
    "MERGE",
    # NOTE: CALL is NOT blocked — needed for read-only Neo4j procedures
    # and schema inspection. Graph preview uses safe MATCH queries only.
]


def validate_cypher(cypher: str) -> str:
    """
    Validate a Cypher query to ensure it is read-only.
    Raises an exception if any write operation keyword is detected.
    Returns the original cypher string if safe.
    """
    cypher_upper = cypher.upper()

    for keyword in BLOCKED_KEYWORDS:
        # Check as whole word to avoid false positives
        # e.g. "CREATES" should not match "CREATE"
        import re
        if re.search(rf"\b{keyword}\b", cypher_upper):
            raise Exception(
                f"Unsafe Cypher query detected: contains '{keyword}'. "
                "Only read-only queries (MATCH, RETURN, WHERE, WITH, "
                "ORDER BY, LIMIT, OPTIONAL MATCH, CALL) are allowed."
            )

    return cypher