from neo4j import GraphDatabase
from config import NEO4J_URI, NEO4J_USER, NEO4J_PASSWORD

driver = GraphDatabase.driver(
    NEO4J_URI,
    auth=(NEO4J_USER, NEO4J_PASSWORD)
)


def get_session():
    """Return a new Neo4j session."""
    return driver.session()


def close_driver():
    """Close the Neo4j driver on shutdown."""
    driver.close()
