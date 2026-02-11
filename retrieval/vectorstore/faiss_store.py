import faiss
import pickle
import numpy as np
import os
from typing import List


class FAISSStore:
    """Unified FAISS store that supports both index building and loading.

    - If `dim` is provided, an empty index is created and embeddings can be
      added via `add_embeddings` followed by `save`.
    - If `dim` is None, the store attempts to load existing index and metadata
      from disk.
    """

    def __init__(self, dim: int | None = None, index_path: str | None = None, metadata_path: str | None = None):
        # Resolve index paths relative to project root by default
        from pathlib import Path
        base = Path(__file__).resolve().parents[2]

        self.index_path = index_path or str(base / "index" / "faiss_index.bin")
        self.metadata_path = metadata_path or str(base / "index" / "metadata.pkl")

        if dim is not None:
            # Create an empty index for building
            self.index = faiss.IndexFlatL2(dim)
            self.metadata: List[dict] = []
            self._is_built = False
        else:
            # Load existing index and metadata
            if not os.path.exists(self.index_path):
                raise FileNotFoundError(f"FAISS index missing at {self.index_path}")

            if not os.path.exists(self.metadata_path):
                raise FileNotFoundError(f"Metadata missing at {self.metadata_path}")

            print("Loading FAISS index...")
            self.index = faiss.read_index(self.index_path)

            print("Loading metadata...")
            with open(self.metadata_path, "rb") as f:
                self.metadata = pickle.load(f)

            self._is_built = True

    # ----------------------------------

    def add_embeddings(self, embeddings: np.ndarray, metadata: List[dict]):
        """Add embeddings and associated metadata into the index."""
        if not isinstance(embeddings, np.ndarray):
            embeddings = np.array(embeddings)

        embeddings = embeddings.astype("float32")

        if embeddings.ndim == 1:
            embeddings = np.expand_dims(embeddings, 0)

        self.index.add(embeddings)
        self.metadata.extend(metadata)
        self._is_built = True

    # ----------------------------------

    def save(self):
        os.makedirs(os.path.dirname(self.index_path) or ".", exist_ok=True)

        print("Saving FAISS index...")
        faiss.write_index(self.index, self.index_path)

        print("Saving metadata...")
        with open(self.metadata_path, "wb") as f:
            pickle.dump(self.metadata, f)

    # ----------------------------------

    def _normalize_scores(self, scores):

        if len(scores) == 0:
            return scores

        max_score = max(scores)
        min_score = min(scores)

        if max_score == min_score:
            return [1.0] * len(scores)

        return [
            1 - ((s - min_score) / (max_score - min_score))
            for s in scores
        ]

    # ----------------------------------

    def search(self, query_vector, top_k=5):

        query_vector = np.array([query_vector]).astype("float32")

        distances, indices = self.index.search(query_vector, top_k)

        scores = distances[0].tolist()
        indices = indices[0].tolist()

        normalized_scores = self._normalize_scores(scores)

        results = []

        for idx, score in zip(indices, normalized_scores):

            if idx == -1 or idx >= len(self.metadata):
                continue

            chunk = self.metadata[idx]

            results.append({
                "text": chunk["text"],
                "metadata": chunk["metadata"],
                "score": float(score),
                "retrieval_type": "vector"
            })

        return results


# Backwards compatibility alias
FaissStore = FAISSStore
