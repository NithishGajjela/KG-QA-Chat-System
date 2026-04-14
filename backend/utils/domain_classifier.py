import re
from typing import Literal

DomainType = Literal["legal", "medical", "general"]

DOMAIN_KEYWORDS: dict[str, list[str]] = {
    "legal": [
        "contract", "liability", "plaintiff", "defendant", "jurisdiction",
        "statute", "clause", "indemnity", "tort", "affidavit", "injunction",
        "attorney", "court", "judgment", "arbitration", "compliance",
        "legislation", "regulation", "breach", "damages", "litigation",
        "settlement", "appeal", "verdict", "testimony", "deposition",
    ],
    "medical": [
        "patient", "diagnosis", "treatment", "symptom", "prognosis",
        "dosage", "clinical", "therapy", "prescription", "pathology",
        "disease", "surgery", "medication", "physician", "hospital",
        "syndrome", "chronic", "acute", "etiology", "contraindication",
        "pharmacology", "anatomy", "biopsy", "radiology", "oncology",
    ],
}


def detect_domain(text: str) -> DomainType:
    """
    Classifies input text into a domain: 'legal', 'medical', or 'general'.

    Uses keyword frequency scoring — no LLM call, no external dependencies.
    Requires at least 2 keyword matches to commit to a domain; otherwise
    returns 'general' so the pipeline behaves exactly as before.
    """
    text_lower = text.lower()
    tokens = set(re.findall(r'\b[a-z]+\b', text_lower))

    scores: dict[str, int] = {
        domain: sum(1 for kw in keywords if kw in tokens)
        for domain, keywords in DOMAIN_KEYWORDS.items()
    }

    best = max(scores, key=lambda d: scores[d])

    if scores[best] >= 2:
        return best  # type: ignore[return-value]
    return "general"


if __name__ == "__main__":
    samples = [
        "The plaintiff filed a claim citing breach of contract and liability clauses.",
        "The patient showed symptoms of chronic fatigue. Prescribed a low dosage treatment.",
        "The company released its quarterly earnings report.",
    ]
    for s in samples:
        print(f"[{detect_domain(s)}] {s[:65]}...")