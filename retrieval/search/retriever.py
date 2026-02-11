from retrieval.embedding.embedder import Embedder
from retrieval.vectorstore.faiss_store import FAISSStore


class Retriever:

    def __init__(self):

        self.embedder = Embedder()
        self.vector_store = FAISSStore()

    def retrieve(self, query, top_k=5):
        """Return top-k vector retrieval results for `query`."""

        # Embed single query -> returns numpy array shape (1, dim)
        query_vector = self.embedder.encode(query)[0]

        return self.vector_store.search(query_vector, top_k)
