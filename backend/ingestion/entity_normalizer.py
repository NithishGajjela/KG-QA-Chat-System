import re
from typing import Optional, List

# entities that should be ignored when building the graph
STOP_ENTITIES = {
    "paper",
    "research",
    "study",
    "author",
    "work",
    "article",
    "document",
    "text",
    "section",
    "chapter",
    "figure",
    "table",
    "data",
    "result",
    "method",
    "approach",
    "system",
    "model",
    "analysis",
    "review",
    "report",
}


def normalize_relation(relation: str) -> str:
    """Convert a relation string into a canonical uppercase form.

    - Lowercase the input
    - Replace spaces and hyphens with underscores
    - Strip out any character that is not alphanumeric or underscore
    - Return the resulting string in UPPERCASE

    Example:
        "born in" -> "BORN_IN"
        "was developed by" -> "WAS_DEVELOPED_BY"
    """
    if not relation:
        return ""

    r = relation.lower()
    # spaces or hyphens to underscore
    r = re.sub(r"[\s\-]+", "_", r)
    # remove non-alphanumeric/underscore
    r = re.sub(r"[^a-z0-9_]", "", r)
    return r.upper()


class CanonicalMapper:
    def __init__(self) -> None:
        # maps a normalized name to its canonical form
        self._aliases: dict[str, str] = {}

    def add_alias(self, raw: str, canonical: str) -> None:
        norm = self._normalize(raw)
        self._aliases[norm] = canonical

    def resolve(self, entity: str) -> str:
        norm = self._normalize(entity)
        return self._aliases.get(norm, norm)

    def build_from_entities(self, entities: List[str]) -> None:
        # populate aliases by checking substring relationships
        # shorter entity maps to longer one when contained
        normalized = [(self._normalize(e), e) for e in entities]
        for norm1, orig1 in normalized:
            for norm2, orig2 in normalized:
                if norm1 != norm2 and norm1 in norm2:
                    # choose longer one as canonical
                    self._aliases[norm1] = orig2

    def _normalize(self, name: str) -> str:
        return name.lower().strip()



def normalize_entity(name: str) -> Optional[str]:
    """
    Normalize entity names and filter out stop words.

    - Lowercase
    - Strip whitespace
    - Collapse multiple spaces
    - Remove leading/trailing punctuation
    - Return None if the cleaned name is in STOP_ENTITIES
    - Apply CanonicalMapper resolution if available (mapper should be
      created and passed externally via a global or similar; for now we
      resolve using a module‑level mapper if set).
    """
    if name is None:
        return None

    name = name.lower().strip()
    name = re.sub(r"\s+", " ", name)
    name = name.strip(".,;:!?\"'()-")

    if not name or name in STOP_ENTITIES:
        return None

    # optional global mapper resolution
    if hasattr(normalize_entity, "_mapper"):
        name = normalize_entity._mapper.resolve(name)

    return name


# allow users of this module to set a mapper if desired

def set_canonical_mapper(mapper: CanonicalMapper) -> None:
    normalize_entity._mapper = mapper


# exports
__all__ = [
    "normalize_entity",
    "normalize_relation",
    "CanonicalMapper",
    "set_canonical_mapper",
    "STOP_ENTITIES",
]
