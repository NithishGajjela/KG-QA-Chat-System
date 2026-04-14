import json
import os
from typing import Optional

# Resolve path relative to this file so it works regardless of where
# the process is launched from.
_ONTOLOGY_DIR = os.path.join(
    os.path.dirname(__file__),   # backend/utils/
    "..",                         # backend/
    "ontologies",                 # backend/ontologies/
)
ONTOLOGY_DIR = os.getenv("ONTOLOGY_DIR", os.path.normpath(_ONTOLOGY_DIR))

# In-memory cache — files are read once per process lifetime
_cache: dict[str, list[str]] = {}


def load_ontology(domain: str) -> list[str]:
    """
    Loads relation types for the given domain from a JSON file.

    Falls back to 'general' if the domain file does not exist.
    Results are cached in memory after the first read.
    """
    if domain in _cache:
        return _cache[domain]

    path = os.path.join(ONTOLOGY_DIR, f"{domain}_relations.json")

    if not os.path.exists(path):
        if domain != "general":
            # silent fallback — don't crash, just use general
            return load_ontology("general")
        return []

    with open(path, "r", encoding="utf-8") as f:
        data = json.load(f)

    relations = data.get("relations", [])
    _cache[domain] = relations
    return relations


def get_ontology_prompt_fragment(domain: str) -> str:
    """
    Returns a single-line string to inject into LLM prompts.
    Empty string for 'general' so prompts are unaffected when domain
    is unknown — identical behaviour to before this feature was added.
    """
    if domain == "general":
        return ""

    relations = load_ontology(domain)
    if not relations:
        return ""

    relation_list = ", ".join(f'"{r}"' for r in relations)
    return (
        f"This document is from the {domain.upper()} domain. "
        f"Prefer these relation types when extracting triples: [{relation_list}]. "
        f"Use these exact strings as predicates where applicable."
    )


if __name__ == "__main__":
    for d in ("legal", "medical", "general", "unknown"):
        print(f"\n[{d}]")
        print(get_ontology_prompt_fragment(d) or "(no hint — general/unknown)")