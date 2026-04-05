from typing import List
from .vector_index import VectorIndex
import os
from config import VECTOR_DB_PATH

# Per-user index cache
_instances: dict[str, VectorIndex] = {}

# Legacy global instance for backward compatibility
_global_instance: VectorIndex | None = None


def get_vector_index(user_id: str | None = None) -> VectorIndex:
    """
    Get a VectorIndex instance, optionally scoped to a user.
    Each user gets their own FAISS index in a separate directory.
    """
    if user_id and user_id != "dev_user":
        if user_id not in _instances:
            base = VECTOR_DB_PATH or "vector_store"
            user_dir = os.path.join(base, user_id)
            os.makedirs(user_dir, exist_ok=True)
            _instances[user_id] = VectorIndex(
                index_path=os.path.join(user_dir, "faiss.index"),
                meta_path=os.path.join(user_dir, "meta.json"),
            )
        return _instances[user_id]

    # Fallback to global instance (dev mode / backward compat)
    global _global_instance
    if _global_instance is None:
        _global_instance = VectorIndex()
    return _global_instance


def add_to_vector_index(
    chunks: List[str],
    user_id: str | None = None,
    document_id: str | None = None,
) -> None:
    """Add chunks to the user's vector index."""
    idx = get_vector_index(user_id)
    idx.add_chunks(chunks)


def vector_search(
    query: str,
    top_k: int = 3,
    user_id: str | None = None,
) -> List[str]:
    """Search the user's vector index."""
    idx = get_vector_index(user_id)
    if idx.is_empty():
        return []
    return idx.search(query, top_k)
