class Reranker:

    def __init__(self):
        # Defer heavy model imports to runtime
        self.model = None
        self.model_name = "cross-encoder/ms-marco-MiniLM-L-6-v2"

    def _load_model(self):
        if self.model is None:
            from sentence_transformers import CrossEncoder
            print(f"Loading reranker model: {self.model_name}")
            self.model = CrossEncoder(self.model_name)

    def rerank(self, query, docs, top_k=5):

        if not docs:
            return []

        self._load_model()

        pairs = [(query, d["text"]) for d in docs]

        scores = self.model.predict(pairs)

        ranked = sorted(
            zip(docs, scores),
            key=lambda x: x[1],
            reverse=True
        )

        return [doc for doc, _ in ranked[:top_k]]
