import re
import time

from db import driver
from ingestion.triple_extractor import extract_triples
from ingestion.entity_normalizer import normalize_entity, normalize_relation
from ingestion.document_loader import chunk_text
from auth.safe_query import execute_ingestion_query

# <<< NEW >>> — domain detection used as fallback if caller doesn't pass domain
from utils.domain_classifier import detect_domain


def build_graph(
    text:        str,
    user_id:     str = "dev_user",
    document_id: str = "default",
    domain:      str | None = None,   # <<< NEW >>> passed in from main.py
) -> dict:
    """
    Extract triples from text and store them in Neo4j.
    All nodes and relationships are tagged with user_id and document_id
    for multi-user data isolation.

    Returns stats about the ingestion.
    """
    # <<< NEW >>> resolve domain once here — if main.py already detected it,
    # use that. If build_graph is called directly without domain (e.g. tests),
    # detect it from the text so nothing breaks.
    if domain is None:
        domain = detect_domain(text)

    chunks = chunk_text(text)
    total_triples = 0

    # ── UNCHANGED ─────────────────────────────────────────────────────────────
    try:
        from vector_store.vector_search import add_to_vector_index
    except ImportError:
        add_to_vector_index = None
    # ── END UNCHANGED ──────────────────────────────────────────────────────────

    # first phase: gather all triples and raw entity names
    all_triples = []
    for i, chunk in enumerate(chunks):
        if i > 0:
            time.sleep(2)

        # <<< MODIFIED >>> was extract_triples(chunk) — now passes domain
        triples = extract_triples(chunk, domain=domain)
        all_triples.extend(triples)

    # ── UNCHANGED — build canonical mapper from all raw entity names ───────────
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
    # ── END UNCHANGED ──────────────────────────────────────────────────────────

    # <<< NEW >>> collect normalized triples to return to main.py for
    # trust_store. Built during the insert phase below so we don't
    # iterate all_triples twice.
    normalized_triples = []

    with driver.session() as session:
        # ── UNCHANGED — constraint creation ───────────────────────────────────
        try:
            session.run(
                "CREATE CONSTRAINT entity_name IF NOT EXISTS "
                "FOR (e:Entity) REQUIRE e.name IS UNIQUE"
            )
        except Exception:
            pass
        # ── END UNCHANGED ──────────────────────────────────────────────────────

        # second phase: insert using normalized/canonical names
        for t in all_triples:
            # <<< MODIFIED >>> normalize_entity now receives domain
            entity1    = normalize_entity(t.get("entity1"), domain=domain)
            entity2    = normalize_entity(t.get("entity2"), domain=domain)
            relation   = normalize_relation(t.get("relation", ""))
            confidence = t.get("confidence", 0.75)

            if not entity1 or not entity2:
                continue

            rel_type = re.sub(r"[^A-Z_]", "", relation)
            if not rel_type:
                continue

            # ── UNCHANGED — Cypher MERGE ───────────────────────────────────────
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
            # ── END UNCHANGED ──────────────────────────────────────────────────

            total_triples += 1

            # <<< NEW >>> accumulate normalized triple for trust_store in main.py
            normalized_triples.append({
                "entity1":    entity1,
                "relation":   relation,
                "entity2":    entity2,
                "confidence": confidence,
                "domain":     domain,
            })

    # ── UNCHANGED — vector index ───────────────────────────────────────────────
    if add_to_vector_index:
        try:
            add_to_vector_index(chunks, user_id=user_id, document_id=document_id)
        except Exception:
            pass
    # ── END UNCHANGED ──────────────────────────────────────────────────────────

    return {
        "chunks_processed": len(chunks),
        "triples_created":  total_triples,
        "triples":          normalized_triples,  # <<< NEW >>> consumed by trust_store in main.py
    }