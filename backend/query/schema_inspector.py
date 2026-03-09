from db import driver


def get_schema() -> dict:
    """
    Inspect the Neo4j graph schema.
    Returns node labels, relationship types, and sample entity names.
    """
    with driver.session() as session:
        # Get node labels
        labels_result = session.run("CALL db.labels()")
        labels = [record["label"] for record in labels_result]

        # Get relationship types
        rels_result = session.run("CALL db.relationshipTypes()")
        relationships = [record["relationshipType"] for record in rels_result]

        # Get sample entity names (up to 50) for better Cypher generation
        sample_entities = []
        try:
            samples = session.run(
                "MATCH (e:Entity) RETURN e.name AS name LIMIT 50"
            )
            sample_entities = [record["name"] for record in samples]
        except Exception:
            pass

    return {
        "nodes": labels,
        "relationships": relationships,
        "sample_entities": sample_entities,
    }
