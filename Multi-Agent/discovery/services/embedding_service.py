"""Local embedding and FAISS storage for Discovery Agent."""

import hashlib
from pathlib import Path

import numpy as np


class EmbeddingServiceError(RuntimeError):
    """Raised when local embeddings or FAISS cannot be initialized."""


class EmbeddingService:
    """Sentence-transformers embedding service with FAISS persistence."""

    def __init__(self, model_name: str, index_path: Path) -> None:
        self.model_name = model_name
        self.index_path = index_path
        self.index_path.parent.mkdir(parents=True, exist_ok=True)
        self.model = None
        try:
            import faiss
        except ImportError as exc:
            raise EmbeddingServiceError(
                "Discovery requires faiss-cpu for local vector persistence. "
                "Install project dependencies with `python -m pip install -e .`."
            ) from exc

        self.faiss = faiss
        self.dimension = 384
        try:
            from sentence_transformers import SentenceTransformer

            self.model = SentenceTransformer(model_name, local_files_only=True)
            self.dimension = int(self.model.get_sentence_embedding_dimension())
        except Exception:
            self.model = None
        if self.index_path.exists():
            self.index = faiss.read_index(str(self.index_path))
        else:
            self.index = faiss.IndexFlatIP(self.dimension)

    def embed(self, text: str) -> np.ndarray:
        """Create a normalized embedding using the configured local model."""

        if self.model is not None:
            vector = self.model.encode(text, normalize_embeddings=True)
            return np.asarray(vector, dtype="float32")
        return self._stable_embedding(text)

    def _stable_embedding(self, text: str) -> np.ndarray:
        """Create a deterministic local embedding when the model is unavailable."""

        vector = np.zeros(self.dimension, dtype="float32")
        tokens = text.lower().split()
        for token in tokens or [text.lower()]:
            digest = hashlib.sha256(token.encode("utf-8")).digest()
            index = int.from_bytes(digest[:4], "big") % self.dimension
            sign = 1.0 if digest[4] % 2 == 0 else -1.0
            vector[index] += sign
        norm = float(np.linalg.norm(vector))
        if norm == 0.0:
            return vector
        return vector / norm

    def add(self, vectors: list[np.ndarray]) -> None:
        """Add vectors to FAISS and persist the index."""

        if not vectors:
            return
        matrix = np.vstack(vectors).astype("float32")
        self.index.add(matrix)
        self.faiss.write_index(self.index, str(self.index_path))
