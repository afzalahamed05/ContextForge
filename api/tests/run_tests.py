import time
import sys
from pathlib import Path

# Ensure project root is on sys.path so package imports resolve when running as a script
ROOT = str(Path(__file__).resolve().parents[2])
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from fastapi.testclient import TestClient
import api.main as main

client = TestClient(main.app)


def assert_eq(a, b, msg=None):
    if a != b:
        raise AssertionError(msg or f"{a} != {b}")


def test_health_is_lightweight():
    print("test_health_is_lightweight...")
    assert main._retriever is None
    assert main._reranker is None
    assert main._generator is None

    resp = client.get("/health")
    assert_eq(resp.status_code, 200)
    assert_eq(resp.json(), {"status": "ok"})
    assert main._retriever is None
    print("ok")


def test_query_with_stubs():
    print("test_query_with_stubs...")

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
    assert_eq(resp.status_code, 200)
    body = resp.json()
    assert body["answer"] == "stub answer"
    assert body["sources"] == ["a.pdf"]
    assert isinstance(body["results"], list)
    print("ok")


def test_query_empty_input():
    print("test_query_empty_input...")
    resp = client.post("/query", json={"q": "", "top_k": 3})
    # either pydantic validation or our empty check
    assert resp.status_code in (422, 400)
    print("ok")


def test_backend_failure_graceful():
    print("test_backend_failure_graceful...")
    class BrokenRetriever:
        def retrieve(self, q, top_k=5):
            raise RuntimeError("no backend")

    main._retriever = BrokenRetriever()

    class StubReranker:
        def rerank(self, q, docs, top_k=5):
            return docs

    class StubGenerator:
        def generate(self, q, docs):
            return "x"

    main._reranker = StubReranker()
    main._generator = StubGenerator()

    resp = client.post("/query", json={"q": "test", "top_k": 3})
    assert_eq(resp.status_code, 503)
    print("ok")


def test_timeout_behavior():
    print("test_timeout_behavior...")
    import time

    class SlowGenerator:
        def generate(self, q, docs):
            time.sleep(3)
            return "slow"

    orig_timeout = main.QUERY_TIMEOUT_SECONDS
    main.QUERY_TIMEOUT_SECONDS = 1

    class StubRetriever:
        def retrieve(self, q, top_k=5):
            return [{"text": "doc1", "metadata": {"doc_name": "a.pdf", "hash": "1"}, "score": 1.0}]

    main._retriever = StubRetriever()
    main._reranker = type("SR", (), {"rerank": lambda self, q, docs, top_k=5: docs})()
    main._generator = SlowGenerator()

    resp = client.post("/query", json={"q": "test timeout", "top_k": 1})

    main.QUERY_TIMEOUT_SECONDS = orig_timeout

    assert_eq(resp.status_code, 504)
    print("ok")


if __name__ == '__main__':
    tests = [
        test_health_is_lightweight,
        test_query_with_stubs,
        test_query_empty_input,
        test_backend_failure_graceful,
        test_timeout_behavior,
    ]

    for t in tests:
        try:
            t()
        except Exception as e:
            print(f"FAIL: {t.__name__}: {e}")
            raise
    print("All API tests passed")
