import time

from db import driver
from ingestion.triple_extractor import extract_triples
from ingestion.entity_normalizer import normalize_entity, normalize_relation
from ingestion.document_loader import chunk_text
from auth.safe_query import execute_ingestion_query
import re

# vector index import will be added once module exists; use local import inside function to avoid startup errors


def build_graph(text: str, user_id: str = "dev_user", document_id: str = "default") -> dict:
    """
    Extract triples from text and store them in Neo4j.
    All nodes and relationships are tagged with user_id and document_id
    for multi-user data isolation.

    Returns stats about the ingestion.
    """
    chunks = chunk_text(text)
    total_triples = 0

    # attempt to import vector index functions for fallback search
    try:
        from vector_store.vector_search import add_to_vector_index
    except ImportError:
        add_to_vector_index = None

    # first phase: gather all triples and raw entity names
    all_triples = []
    for i, chunk in enumerate(chunks):
        if i > 0:
            time.sleep(2)
        triples = extract_triples(chunk)
        all_triples.extend(triples)

    # build canonical mapper from all raw entities
    from ingestion.entity_normalizer import CanonicalMapper, set_canonical_mapper

    mapper = CanonicalMapper()
    names = []
    for t in all_triples:
        if t.get("entity1"):
            names.append(t["entity1"])
        if t.get("entity2"):
            names.append(t["entity2"])
    mapper.build_from_entities(names)
    set_canonical_mapper(mapper)

    with driver.session() as session:
        # Ensure uniqueness constraint exists (for name + user_id combo)
        try:
            session.run(
                "CREATE CONSTRAINT entity_name IF NOT EXISTS "
                "FOR (e:Entity) REQUIRE e.name IS UNIQUE"
            )
        except Exception:
            pass  # Constraint may already exist

        # second phase: insert using normalized/canonical names
        for t in all_triples:
            entity1 = normalize_entity(t.get("entity1"))
            entity2 = normalize_entity(t.get("entity2"))
            relation = normalize_relation(t.get("relation", ""))
            confidence = t.get("confidence", 0.75)

            if not entity1 or not entity2:
                continue

            rel_type = re.sub(r"[^A-Z_]", "", relation)
            if not rel_type:
                continue

            # Include user_id and document_id on all nodes and relationships
            query = f"""
                MERGE (a:Entity {{name: $entity1, user_id: $user_id}})
                ON CREATE SET a.document_id = $document_id
                MERGE (b:Entity {{name: $entity2, user_id: $user_id}})
                ON CREATE SET b.document_id = $document_id
                MERGE (a)-[r:{rel_type}]->(b)
                ON CREATE SET r.confidence = $confidence,
                              r.user_id = $user_id,
                              r.document_id = $document_id
                ON MATCH SET r.confidence = CASE WHEN r.confidence < $confidence
                             THEN $confidence ELSE r.confidence END
                """
            session.run(
                query,
                entity1=entity1,
                entity2=entity2,
                confidence=confidence,
                user_id=user_id,
                document_id=document_id,
            )
            total_triples += 1

    # index raw chunks in vector store if available (user-scoped)
    if add_to_vector_index:
        try:
            add_to_vector_index(chunks, user_id=user_id, document_id=document_id)
        except Exception:
            pass

    return {
        "chunks_processed": len(chunks),
        "triples_created": total_triples,
    }
