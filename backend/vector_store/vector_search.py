from typing import List
from .vector_index import VectorIndex

_instance: VectorIndex | None = None


def get_vector_index() -> VectorIndex:
    global _instance
    if _instance is None:
        _instance = VectorIndex()
    return _instance


def add_to_vector_index(chunks: List[str]) -> None:
    idx = get_vector_index()
    idx.add_chunks(chunks)


def vector_search(query: str, top_k: int = 3) -> List[str]:
    idx = get_vector_index()
    if idx.is_empty():
        return []
    return idx.search(query, top_k)
