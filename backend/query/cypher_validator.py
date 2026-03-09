BLOCKED_KEYWORDS = [
    "DELETE", "DROP", "REMOVE", "SET",
    "CREATE", "MERGE", "DETACH", "CALL",
    "LOAD CSV", "FOREACH",
]


def validate_cypher(query: str) -> str:
    """
    Validate a Cypher query to ensure it is read-only.
    Raises an exception if destructive keywords are found.
    """
    upper_query = query.upper()

    for keyword in BLOCKED_KEYWORDS:
        if keyword in upper_query:
            raise ValueError(
                f"Unsafe Cypher query detected: contains '{keyword}'. "
                "Only read-only queries (MATCH, RETURN, WHERE) are allowed."
            )

    return query
