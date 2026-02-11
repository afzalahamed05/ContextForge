from tqdm import tqdm
import numpy as np
from retrieval.utils.config_loader import load_retrieval_config


class Embedder:

    def __init__(self, model_name: str | None = None, batch_size: int | None = None):
        """Lazy-load SentenceTransformer to avoid heavy imports at module import time."""
        config = load_retrieval_config()

        self.model_name = model_name or config.get("embedding_model", "sentence-transformers/all-MiniLM-L6-v2")
        self.batch_size = batch_size or config.get("batch_size", 32)

        self.model = None

    def _load_model(self):
        if self.model is None:
            print(f"Loading embedding model: {self.model_name}")
            from sentence_transformers import SentenceTransformer
            self.model = SentenceTransformer(self.model_name)

    def embed_texts(self, texts):
        """Generate embeddings for a list of texts in batches."""
        self._load_model()

        embeddings = []

        for i in tqdm(range(0, len(texts), self.batch_size)):

            batch = texts[i:i + self.batch_size]

            batch_embeddings = self.model.encode(
                batch,
                show_progress_bar=False,
                normalize_embeddings=True
            )

            embeddings.extend(batch_embeddings)

        return np.array(embeddings)

    def encode(self, texts):
        """Compatibility wrapper: accepts string or list and returns numpy array."""
        if isinstance(texts, str):
            texts = [texts]

        return self.embed_texts(texts)
