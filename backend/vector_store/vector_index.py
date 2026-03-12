import os
import json
from typing import List, Optional

import faiss
import numpy as np

from config import VECTOR_DB_PATH
from .embedding_utils import get_embedding


class VectorIndex:
    def __init__(
        self,
        index_path: str = None,
        meta_path: str = None,
    ):
        base = VECTOR_DB_PATH or "vector_store"
        os.makedirs(base, exist_ok=True)
        self._index_path = index_path or os.path.join(base, "faiss.index")
        self._meta_path = meta_path or os.path.join(base, "meta.json")
        self._index: Optional[faiss.IndexFlatL2] = None
        self._chunks: List[str] = []
        self._dim: int = 768
        self.load()

    def add_chunks(self, chunks: List[str]) -> None:
        vectors = []
        for chunk in chunks:
            emb = get_embedding(chunk)
            if emb is None:
                continue
            vectors.append(emb)
            self._chunks.append(chunk)

        if not vectors:
            return

        arr = np.array(vectors, dtype="float32")
        if self._index is None:
            self._index = faiss.IndexFlatL2(self._dim)
        self._index.add(arr)
        self.save()

    def search(self, query: str, top_k: int = 3) -> List[str]:
        if self._index is None or self._index.ntotal == 0:
            return []
        emb = get_embedding(query)
        if emb is None:
            return []
        qarr = np.array([emb], dtype="float32")
        distances, indices = self._index.search(qarr, top_k)
        results = []
        for idx in indices[0]:
            if idx < len(self._chunks):
                results.append(self._chunks[idx])
        return results

    def save(self) -> None:
        if self._index is not None:
            faiss.write_index(self._index, self._index_path)
        try:
            with open(self._meta_path, "w", encoding="utf-8") as f:
                json.dump(self._chunks, f)
        except Exception:
            pass

    def load(self) -> None:
        if os.path.exists(self._index_path):
            try:
                self._index = faiss.read_index(self._index_path)
            except Exception:
                self._index = None
        if os.path.exists(self._meta_path):
            try:
                with open(self._meta_path, "r", encoding="utf-8") as f:
                    self._chunks = json.load(f)
            except Exception:
                self._chunks = []

    def is_empty(self) -> bool:
        return self._index is None or self._index.ntotal == 0
