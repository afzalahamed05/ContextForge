from retrieval.utils.loader import load_chunks
from retrieval.embedding.embedder import Embedder
from retrieval.vectorstore.faiss_store import FAISSStore

print("Loading chunks...")
texts, metadata = load_chunks()

print("Generating embeddings...")
embedder = Embedder()
embeddings = embedder.embed_texts(texts)

print("Building FAISS index...")
store = FAISSStore(dim=embeddings.shape[1])
# Store chunks with full structure expected by FaissStore.search
chunks = [{"text": t, "metadata": m} for t, m in zip(texts, metadata)]
store.add_embeddings(embeddings, chunks)

print("Saving index...")
store.save()

print("Index build complete.")
