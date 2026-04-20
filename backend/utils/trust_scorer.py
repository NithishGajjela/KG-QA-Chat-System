import math
from dataclasses import dataclass, field
from typing import Optional


@dataclass
class TrustScore:
    subject:    str
    predicate:  str
    object:     str
    confidence: float       = 1.0
    frequency:  int         = 1
    sources:    list[str]   = field(default_factory=list)
    domain:     str         = "general"

    @property
    def score(self) -> float:
        """
        Composite trust score in the range 0.0 – 1.0.

        Weights:
          50% — raw LLM confidence
          30% — log-damped frequency (saturates around 10 occurrences)
          20% — source diversity (saturates at 3 distinct sources)
        """
        freq_bonus   = min(1.0, math.log1p(self.frequency) / math.log1p(10))
        source_bonus = min(1.0, len(set(self.sources)) / 3.0)

        return round(
            0.5 * self.confidence +
            0.3 * freq_bonus      +
            0.2 * source_bonus,
            4,
        )

    def is_trustworthy(self, threshold: float = 0.4) -> bool:
        return self.score >= threshold


class TrustScoreStore:
    """
    In-memory store for triple trust scores.

    Duplicate triples (same subject/predicate/object) are merged:
    frequency is incremented, confidence is averaged, and new source
    IDs are appended. This means a triple seen in multiple documents
    with consistent confidence will naturally outscore a one-off extraction.
    """

    def __init__(self) -> None:
        self._store: dict[tuple[str, str, str], TrustScore] = {}

    # ── internal ──────────────────────────────────────────────────────────────

    @staticmethod
    def _key(subject: str, predicate: str, obj: str) -> tuple[str, str, str]:
        return (subject.lower(), predicate.lower(), obj.lower())

    # ── public API ────────────────────────────────────────────────────────────

    def add(
        self,
        subject:    str,
        predicate:  str,
        object:     str,
        confidence: float           = 1.0,
        source:     Optional[str]   = None,
        domain:     str             = "general",
    ) -> TrustScore:
        """
        Adds a new triple or merges it with an existing one.
        Returns the updated TrustScore entry.
        """
        key = self._key(subject, predicate, object)

        if key in self._store:
            entry = self._store[key]
            entry.frequency  += 1
            entry.confidence  = round((entry.confidence + confidence) / 2.0, 4)
            if source and source not in entry.sources:
                entry.sources.append(source)
        else:
            entry = TrustScore(
                subject    = subject,
                predicate  = predicate,
                object     = object,
                confidence = confidence,
                frequency  = 1,
                sources    = [source] if source else [],
                domain     = domain,
            )
            self._store[key] = entry

        return entry

    def get(
        self,
        subject:   str,
        predicate: str,
        object:    str,
    ) -> Optional[TrustScore]:
        return self._store.get(self._key(subject, predicate, object))

    def filter_trusted(self, threshold: float = 0.4) -> list[TrustScore]:
        """Returns triples above the threshold, sorted best-first."""
        return sorted(
            [ts for ts in self._store.values() if ts.is_trustworthy(threshold)],
            key=lambda x: x.score,
            reverse=True,
        )

    def all_scores(self) -> list[TrustScore]:
        return list(self._store.values())

    def clear(self) -> None:
        """Reset store — useful between test runs or user sessions."""
        self._store.clear()

    # ── NEW: answer-level confidence ──────────────────────────────────────────

    def get_answer_confidence(self, triples: list[dict]) -> str:
        """
        Converts raw triple confidence scores into a user-facing label.

        Called by answer_generator.py to set the confidence badge.

        Returns: "high" | "medium" | "low"
        """
        if not triples:
            return "low"

        scores = [t.get("confidence", 0.75) for t in triples]
        avg    = sum(scores) / len(scores)
        count  = len(scores)

        # High: many triples found with good average confidence
        if avg >= 0.85 and count >= 3:
            return "high"

        # Medium: reasonable confidence or fewer triples
        if avg >= 0.70 or count >= 2:
            return "medium"

        return "low"


# ── test/demo ────────────────────────────────────────────────────────────────

if __name__ == "__main__":
    store = TrustScoreStore()

    store.add("aspirin",      "treats",  "headache", confidence=0.90, source="doc_1")
    store.add("aspirin",      "treats",  "headache", confidence=0.85, source="doc_2")
    store.add("aspirin",      "treats",  "headache", confidence=0.70, source="doc_3")
    store.add("ibuprofen",    "treats",  "fever",    confidence=0.40, source="doc_1")
    store.add("unknown_drug", "treats",  "disease",  confidence=0.10)

    print("\n── all scores ──────────────────────────────")
    for ts in store.all_scores():
        print(f"  {ts.subject} -[{ts.predicate}]-> {ts.object}  score={ts.score}")

    print("\n── trusted only (≥ 0.40) ───────────────────")
    for ts in store.filter_trusted(0.40):
        print(f"  {ts.subject} -[{ts.predicate}]-> {ts.object}  score={ts.score}")

    # Demo for answer confidence
    sample_triples = [
        {"confidence": 0.9},
        {"confidence": 0.85},
        {"confidence": 0.8},
    ]

    print("\n── answer confidence ───────────────────────")
    print(store.get_answer_confidence(sample_triples))