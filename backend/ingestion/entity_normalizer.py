import re
from typing import Optional, List
from utils.ontology_loader import load_ontology


# <<< UPDATED >>> ──────────────────────────────────────────────────────────────
# Domain-aware stop entities

BASE_STOP_ENTITIES = {
    "paper", "research", "study", "author", "work",
    "article", "document", "text", "section", "chapter",
    "figure", "table", "result", "method", "approach",
    "review", "report",
}

DOMAIN_SAFE_ENTITIES = {
    "medical": {"system", "model", "analysis", "data"},
    "legal":   {"system", "data", "analysis"},
    "general": set(),
}

def get_stop_entities(domain: str = "general") -> set:
    """
    Returns the effective stop entity set for a given domain.
    """
    safe = DOMAIN_SAFE_ENTITIES.get(domain, set())
    return BASE_STOP_ENTITIES - safe
# <<< END UPDATED >>> ──────────────────────────────────────────────────────────


# <<< EXISTING >>> ─────────────────────────────────────────────────────────────
SYNONYM_MAP: dict[str, dict[str, str]] = {
    "general": {
        "ml": "machine learning",
        "ai": "artificial intelligence",
        "nn": "neural network",
        "dl": "deep learning",
        "nlp": "natural language processing",
        "cv": "computer vision",
        "db": "database",
        "os": "operating system",
        "api": "application programming interface",
        "ui": "user interface",
        "ux": "user experience",
        "gpu": "graphics processing unit",
        "cpu": "central processing unit",
    },
    "medical": {
        "heart attack": "myocardial infarction",
        "high blood pressure": "hypertension",
        "low blood pressure": "hypotension",
        "sugar disease": "diabetes",
        "diabetes mellitus": "diabetes",
        "cancer": "malignant neoplasm",
        "painkiller": "analgesic",
        "blood thinner": "anticoagulant",
        "fits": "seizure",
        "stroke": "cerebrovascular accident",
        "htn": "hypertension",
        "dm": "diabetes",
        "mi": "myocardial infarction",
        "cva": "cerebrovascular accident",
        "bp": "blood pressure",
        "hr": "heart rate",
    },
    "legal": {
        "lawsuit": "legal action",
        "deal": "contract",
        "breaking the law": "statutory violation",
        "lawyer": "attorney",
        "lawyer's": "attorney",
        "sue": "file legal action",
        "fired": "wrongful termination",
        "ip": "intellectual property",
        "nda": "non-disclosure agreement",
        "tos": "terms of service",
        "sla": "service level agreement",
    },
}


# <<< NEW >>> runtime synonym registration
def register_synonyms(domain: str, synonyms: dict[str, str]) -> None:
    """
    Allows runtime synonym registration for a specific domain.
    """
    if domain not in SYNONYM_MAP:
        SYNONYM_MAP[domain] = {}
    SYNONYM_MAP[domain].update(synonyms)
# <<< END NEW >>>


def resolve_synonym(name: str, domain: str = "general") -> str:
    domain_map = SYNONYM_MAP.get(domain, {})
    general_map = SYNONYM_MAP.get("general", {})

    if name in domain_map:
        return domain_map[name]
    if name in general_map:
        return general_map[name]

    return name
# <<< END EXISTING >>> ─────────────────────────────────────────────────────────


def normalize_relation(relation: str) -> str:
    if not relation:
        return ""

    r = relation.lower()
    r = re.sub(r"[\s\-]+", "_", r)
    r = re.sub(r"[^a-z0-9_]", "", r)
    return r.upper()


class CanonicalMapper:
    def __init__(self) -> None:
        self._aliases: dict[str, str] = {}

    def add_alias(self, raw: str, canonical: str) -> None:
        norm = self._normalize(raw)
        self._aliases[norm] = canonical

    def resolve(self, entity: str) -> str:
        norm = self._normalize(entity)
        return self._aliases.get(norm, norm)

    def build_from_entities(self, entities: List[str]) -> None:
        normalized = [(self._normalize(e), e) for e in entities]
        for norm1, orig1 in normalized:
            for norm2, orig2 in normalized:
                if norm1 != norm2 and norm1 in norm2:
                    self._aliases[norm1] = orig2

    def _normalize(self, name: str) -> str:
        return name.lower().strip()


# <<< UPDATED >>> normalize_entity uses domain-aware stop entities
def normalize_entity(name: str, domain: str = "general") -> Optional[str]:
    if name is None:
        return None

    name = name.lower().strip()
    name = re.sub(r"\s+", " ", name)
    name = name.strip(".,;:!?\"'()-")

    # <<< CHANGED LINE >>>
    if not name or name in get_stop_entities(domain):
        return None

    # filter numeric
    if re.fullmatch(r"[\d\s\.\,\%]+", name):
        return None

    # filter very short tokens
    if len(name) < 2:
        return None

    # synonym resolution
    name = resolve_synonym(name, domain)

    # canonical mapper
    if hasattr(normalize_entity, "_mapper"):
        name = normalize_entity._mapper.resolve(name)

    return name
# <<< END UPDATED >>>


def set_canonical_mapper(mapper: CanonicalMapper) -> None:
    normalize_entity._mapper = mapper


__all__ = [
    "normalize_entity",
    "normalize_relation",
    "CanonicalMapper",
    "set_canonical_mapper",
    "BASE_STOP_ENTITIES",
    "DOMAIN_SAFE_ENTITIES",
    "get_stop_entities",
    "SYNONYM_MAP",
    "resolve_synonym",
    "register_synonyms",
]