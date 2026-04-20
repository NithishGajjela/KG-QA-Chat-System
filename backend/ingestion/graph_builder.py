import re
import time

from db import driver
from ingestion.triple_extractor import extract_triples
from ingestion.entity_normalizer import normalize_entity, normalize_relation
from ingestion.document_loader import chunk_text
from utils.domain_classifier import detect_domain


def build_graph(
    text: str,
    user_id: str = "dev_user",
    document_id: str = "default",
    domain: str | None = None,
) -> dict:
    """
    Extract triples from text and store them in Neo4j.
    Each node and relationship is tagged with user_id, document_id,
    and source_chunk for traceability.

    Returns ingestion stats and normalized triples.
    """

    if domain is None:
        domain = detect_domain(text)

    chunks = chunk_text(text)
    total_triples = 0

    try:
        from vector_store.vector_search import add_to_vector_index
    except ImportError:
        add_to_vector_index = None

    # Collect triples along with their chunk_id
    all_triples = []
    for i, chunk in enumerate(chunks):
        if i > 0:
            time.sleep(2)

        triples = extract_triples(chunk, domain=domain)

        for t in triples:
            t["chunk_id"] = i  # attach source chunk
            all_triples.append(t)

    # Build canonical entity mapping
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

    normalized_triples = []

    with driver.session() as session:
        # Ensure uniqueness of entity nodes
        try:
            session.run(
                "CREATE CONSTRAINT entity_name IF NOT EXISTS "
                "FOR (e:Entity) REQUIRE e.name IS UNIQUE"
            )
        except Exception:
            pass

        for t in all_triples:
            entity1 = normalize_entity(t.get("entity1"), domain=domain)
            entity2 = normalize_entity(t.get("entity2"), domain=domain)
            relation = normalize_relation(t.get("relation", ""))
            confidence = t.get("confidence", 0.75)
            chunk_id = t.get("chunk_id")

            if not entity1 or not entity2:
                continue

            rel_type = re.sub(r"[^A-Z_]", "", relation)
            if not rel_type:
                continue

            query = f"""
                MERGE (a:Entity {{name: $entity1, user_id: $user_id}})
                ON CREATE SET a.document_id = $document_id,
                              a.source_chunk = $chunk_id

                MERGE (b:Entity {{name: $entity2, user_id: $user_id}})
                ON CREATE SET b.document_id = $document_id,
                              b.source_chunk = $chunk_id

                MERGE (a)-[r:{rel_type}]->(b)
                ON CREATE SET r.confidence = $confidence,
                              r.user_id = $user_id,
                              r.document_id = $document_id,
                              r.source_chunk = $chunk_id
                ON MATCH SET r.confidence = CASE
                    WHEN r.confidence < $confidence THEN $confidence
                    ELSE r.confidence
                END
            """

            session.run(
                query,
                entity1=entity1,
                entity2=entity2,
                confidence=confidence,
                user_id=user_id,
                document_id=document_id,
                chunk_id=chunk_id,
            )

            total_triples += 1

            normalized_triples.append({
                "entity1": entity1,
                "relation": relation,
                "entity2": entity2,
                "confidence": confidence,
                "domain": domain,
                "chunk_id": chunk_id,  # important for answer retrieval
            })

    # Store chunks in vector index (for retrieval fallback)
    if add_to_vector_index:
        try:
            add_to_vector_index(chunks, user_id=user_id, document_id=document_id)
        except Exception:
            pass

    return {
        "chunks_processed": len(chunks),
        "triples_created": total_triples,
        "triples": normalized_triples,
    }