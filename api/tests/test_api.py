from fastapi.testclient import TestClient
import time
import asyncio

import api.main as main

client = TestClient(main.app)


def test_health_is_lightweight():
    # module-level singletons should not be initialized by health
    assert getattr(main, "_retriever") is None
    assert getattr(main, "_reranker") is None
    assert getattr(main, "_generator") is None

    resp = client.get("/health")
    assert resp.status_code == 200
    assert resp.json() == {"status": "ok"}

    # still not initialized
    assert getattr(main, "_retriever") is None


def test_query_with_stubs():
    # Provide lightweight stubs for backends
    class StubRetriever:
        def retrieve(self, q, top_k=5):
            return [{"text": "doc1", "metadata": {"doc_name": "a.pdf", "hash": "1"}, "score": 1.0}]

    class StubReranker:
        def rerank(self, q, docs, top_k=5):
            return docs

    class StubGenerator:
        def generate(self, q, docs):
            return "stub answer"

    main._retriever = StubRetriever()
    main._reranker = StubReranker()
    main._generator = StubGenerator()

    resp = client.post("/query", json={"q": "test query", "top_k": 3})
    assert resp.status_code == 200
    body = resp.json()
    assert "answer" in body and body["answer"] == "stub answer"
    assert "sources" in body and body["sources"] == ["a.pdf"]
    assert "results" in body and isinstance(body["results"], list)


def test_query_empty_input():
    resp = client.post("/query", json={"q": "", "top_k": 3})
    assert resp.status_code == 422 or resp.status_code == 400


def test_backend_failure_graceful():
    # Make retriever raise
    class BrokenRetriever:
        def retrieve(self, q, top_k=5):
            raise RuntimeError("no backend")

    main._retriever = BrokenRetriever()
    # keep reranker and generator as stubs
    class StubReranker:
        def rerank(self, q, docs, top_k=5):
            return docs

    class StubGenerator:
        def generate(self, q, docs):
            return "x"

    main._reranker = StubReranker()
    main._generator = StubGenerator()

    resp = client.post("/query", json={"q": "test", "top_k": 3})
    assert resp.status_code == 503


def test_timeout_behavior():
    # Make generator sleep longer than timeout
    class SlowGenerator:
        def generate(self, q, docs):
            time.sleep(3)
            return "slow"

    # reduce timeout for test
    orig_timeout = main.QUERY_TIMEOUT_SECONDS
    main.QUERY_TIMEOUT_SECONDS = 1

    main._retriever = None

    class StubRetriever:
        def retrieve(self, q, top_k=5):
            return [{"text": "doc1", "metadata": {"doc_name": "a.pdf", "hash": "1"}, "score": 1.0}]

    main._retriever = StubRetriever()
    main._reranker = type("SR", (), {"rerank": lambda self, q, docs, top_k=5: docs})()

    main._generator = SlowGenerator()

    resp = client.post("/query", json={"q": "test timeout", "top_k": 1})

    # restore
    main.QUERY_TIMEOUT_SECONDS = orig_timeout

    assert resp.status_code == 504
