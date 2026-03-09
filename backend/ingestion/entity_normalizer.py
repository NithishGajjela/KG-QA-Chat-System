import re


def normalize_entity(name: str) -> str:
    """
    Normalize entity names to reduce duplicates.

    - Lowercase
    - Strip whitespace
    - Collapse multiple spaces
    - Remove leading/trailing punctuation
    """
    name = name.lower().strip()
    name = re.sub(r"\s+", " ", name)
    name = name.strip(".,;:!?\"'()-")
    return name
