from rank_bm25 import BM25Okapi
from retrieval.utils.loader import load_chunks
import pickle
import os

class BM25Index:

    def __init__(self):

        texts, metadata = load_chunks()

        self.texts = texts
        self.metadata = metadata

        tokenized = [t.split() for t in texts]

        self.index = BM25Okapi(tokenized)

    def save(self):
        from pathlib import Path
        base = Path(__file__).resolve().parents[2]
        index_dir = base / "index"
        index_dir.mkdir(parents=True, exist_ok=True)

        with open(index_dir / "bm25.pkl", "wb") as f:
            pickle.dump(self, f)

    @staticmethod
    def load():
        from pathlib import Path
        base = Path(__file__).resolve().parents[2]
        path = base / "index" / "bm25.pkl"
        with open(path, "rb") as f:
            return pickle.load(f)
    def search(self, query, k=5):

        scores = self.index.get_scores(query.split())

        ranked = sorted(
            list(enumerate(scores)),
            key=lambda x: x[1],
            reverse=True
        )[:k]

        return [
            {
                "text": self.texts[i],
                "metadata": self.metadata[i],
                "score": float(score),
                "retrieval_type": "bm25"
            }
            for i, score in ranked
        ]
