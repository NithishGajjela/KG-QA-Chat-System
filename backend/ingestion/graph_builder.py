import time

from db import driver
from ingestion.triple_extractor import extract_triples
from ingestion.entity_normalizer import normalize_entity
from ingestion.document_loader import chunk_text


def build_graph(text: str) -> dict:
    """
    Extract triples from text and store them in Neo4j.
    Returns stats about the ingestion.
    """
    chunks = chunk_text(text)
    total_triples = 0

    with driver.session() as session:
        # Ensure uniqueness constraint exists
        try:
            session.run(
                "CREATE CONSTRAINT entity_name IF NOT EXISTS "
                "FOR (e:Entity) REQUIRE e.name IS UNIQUE"
            )
        except Exception:
            pass  # Constraint may already exist

        for i, chunk in enumerate(chunks):
            # Rate limit: wait between chunks to avoid Gemini quota errors
            if i > 0:
                time.sleep(2)

            triples = extract_triples(chunk)

            for head, relation, tail in triples:
                head = normalize_entity(head)
                tail = normalize_entity(tail)

                if not head or not tail:
                    continue

                query = """
                MERGE (a:Entity {name: $head})
                MERGE (b:Entity {name: $tail})
                MERGE (a)-[:RELATION {type: $relation}]->(b)
                """
                session.run(query, head=head, tail=tail, relation=relation)
                total_triples += 1

    return {
        "chunks_processed": len(chunks),
        "triples_created": total_triples,
    }
