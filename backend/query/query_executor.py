from db import driver
from query.cypher_generator import generate_cypher
from query.cypher_validator import validate_cypher
from utils.retry_logic import retry_with_backoff


def execute_question(question: str) -> tuple[str, list[dict]]:
    """
    Full pipeline: generate Cypher → validate → execute → return results.
    Uses retry logic in case LLM produces invalid Cypher.
    """

    def _try_execute(q: str) -> tuple[str, list[dict]]:
        cypher = generate_cypher(q)
        cypher = validate_cypher(cypher)

        with driver.session() as session:
            result = session.run(cypher)
            data = [record.data() for record in result]

        return cypher, data

    return retry_with_backoff(_try_execute, question)
