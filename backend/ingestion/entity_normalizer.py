import re
from typing import Optional, List
from utils.ontology_loader import load_ontology   # if you add direct calls later

# entities that should be ignored when building the graph
# ── UNCHANGED ─────────────────────────────────────────────────────────────────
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
# ── END UNCHANGED ──────────────────────────────────────────────────────────────


# <<< NEW >>> ───────────────────────────────────────────────────────────────────
# Domain-specific synonym maps.
# Key   = the raw variant the LLM tends to produce.
# Value = the canonical term to store in the graph.
#
# Add entries here as you discover inconsistencies in extracted triples.
# "general" entries apply regardless of domain.
SYNONYM_MAP: dict[str, dict[str, str]] = {
    "general": {
        "ml":                        "machine learning",
        "ai":                        "artificial intelligence",
        "nn":                        "neural network",
        "dl":                        "deep learning",
        "nlp":                       "natural language processing",
        "cv":                        "computer vision",
        "db":                        "database",
        "os":                        "operating system",
        "api":                       "application programming interface",
        "ui":                        "user interface",
        "ux":                        "user experience",
        "gpu":                       "graphics processing unit",
        "cpu":                       "central processing unit",
    },
    "medical": {
        "heart attack":              "myocardial infarction",
        "high blood pressure":       "hypertension",
        "low blood pressure":        "hypotension",
        "sugar disease":             "diabetes",
        "diabetes mellitus":         "diabetes",
        "cancer":                    "malignant neoplasm",
        "painkiller":                "analgesic",
        "blood thinner":             "anticoagulant",
        "fits":                      "seizure",
        "stroke":                    "cerebrovascular accident",
        "htn":                       "hypertension",
        "dm":                        "diabetes",
        "mi":                        "myocardial infarction",
        "cva":                       "cerebrovascular accident",
        "bp":                        "blood pressure",
        "hr":                        "heart rate",
    },
    "legal": {
        "lawsuit":                   "legal action",
        "deal":                      "contract",
        "breaking the law":          "statutory violation",
        "lawyer":                    "attorney",
        "lawyer's":                  "attorney",
        "sue":                       "file legal action",
        "fired":                     "wrongful termination",
        "ip":                        "intellectual property",
        "nda":                       "non-disclosure agreement",
        "tos":                       "terms of service",
        "sla":                       "service level agreement",
    },
}


def resolve_synonym(name: str, domain: str = "general") -> str:
    """
    Resolves a normalized entity name against the synonym map.
    Checks domain-specific entries first, then falls back to general.
    Returns the canonical form, or the original name if no match found.
    """
    domain_map   = SYNONYM_MAP.get(domain, {})
    general_map  = SYNONYM_MAP.get("general", {})

    # domain-specific takes priority over general
    if name in domain_map:
        return domain_map[name]
    if name in general_map:
        return general_map[name]

    return name
# <<< END NEW >>> ───────────────────────────────────────────────────────────────


# ── UNCHANGED ─────────────────────────────────────────────────────────────────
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
# ── END UNCHANGED ──────────────────────────────────────────────────────────────


# <<< MODIFIED >>> — added `domain` parameter; all existing steps unchanged
def normalize_entity(name: str, domain: str = "general") -> Optional[str]:
    """
    Normalize entity names and filter out noise.

    Existing behaviour (unchanged):
    - Lowercase, strip whitespace, collapse spaces
    - Strip leading/trailing punctuation
    - Return None if cleaned name is in STOP_ENTITIES
    - Apply CanonicalMapper if set via set_canonical_mapper()

    NEW additions:
    - Filter purely numeric tokens  (e.g. "1", "2023", "3.5")
    - Filter single-character tokens after cleaning
    - Resolve synonyms via SYNONYM_MAP (domain-specific then general)
    """
    if name is None:
        return None

    # ── UNCHANGED cleaning steps ───────────────────────────────────────────────
    name = name.lower().strip()
    name = re.sub(r"\s+", " ", name)
    name = name.strip(".,;:!?\"'()-")

    if not name or name in STOP_ENTITIES:
        return None
    # ── END UNCHANGED ──────────────────────────────────────────────────────────

    # <<< NEW >>> filter 1 — purely numeric tokens add no graph value
    if re.fullmatch(r"[\d\s\.\,\%]+", name):
        return None

    # <<< NEW >>> filter 2 — single character left after cleaning is noise
    if len(name) < 2:
        return None

    # <<< NEW >>> synonym resolution — runs before CanonicalMapper so the
    #             mapper sees the canonical form, not the raw variant
    name = resolve_synonym(name, domain)

    # ── UNCHANGED — optional global mapper resolution ──────────────────────────
    if hasattr(normalize_entity, "_mapper"):
        name = normalize_entity._mapper.resolve(name)
    # ── END UNCHANGED ──────────────────────────────────────────────────────────

    return name


# ── UNCHANGED ─────────────────────────────────────────────────────────────────
def set_canonical_mapper(mapper: CanonicalMapper) -> None:
    normalize_entity._mapper = mapper


__all__ = [
    "normalize_entity",
    "normalize_relation",
    "CanonicalMapper",
    "set_canonical_mapper",
    "STOP_ENTITIES",
    "SYNONYM_MAP",        # <<< NEW >>> exported so callers can extend it at runtime
    "resolve_synonym",    # <<< NEW >>> exported for direct use in tests / other modules
]
# ── END UNCHANGED ──────────────────────────────────────────────────────────────