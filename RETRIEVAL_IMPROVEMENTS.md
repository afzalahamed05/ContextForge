# Retrieval System Improvements - Implementation Guide

## Overview

This document describes the four major retrieval intelligence improvements implemented in the ContextForge RAG system:

1. **Acronym Expansion Pre-Processor** — Expands financial/compliance acronyms before retrieval
2. **Query Rewriting** — Enhances user queries with context and explicit requirements
3. **Semantic Chunking** — Sentence-aware document chunking with overlap
4. **Hybrid Retrieval Scoring** — BM25 + Vector Search with weighted scoring

---

## Architecture

### Retrieval Pipeline Order

```
User Query
  ↓
[1] Acronym Expansion (preprocessing/query_expander.py)
  ↓
[2] Query Rewriting (preprocessing/query_rewriter.py)
  ↓
[3] Hybrid Retrieval (retrieval/hybrid/hybrid_retriever.py)
  ├── Vector Search (embedding-based)
  ├── BM25 Search (keyword-based)
  ├── Score Normalization
  ├── Score Combination (configurable weights)
  └── Title/Heading Boost
  ↓
[4] Generation (generation/generation.py)
```

---

## Feature 1: Acronym Expansion Pre-Processor

**File:** `preprocessing/query_expander.py`

### Purpose

Expands known financial and compliance acronyms to improve retrieval relevance by making implicit acronyms explicit.

### How It Works

```python
from preprocessing.query_expander import expand_acronyms

query = "What is RBI?"
expanded = expand_acronyms(query)
# Output: "What is RBI (Reserve Bank of India)?"
```

### Supported Acronyms

- RBI — Reserve Bank of India
- GST — Goods and Services Tax
- BSBDA — Basic Savings Bank Deposit Account
- KYC — Know Your Customer
- AML — Anti-Money Laundering
- NEFT — National Electronic Funds Transfer
- RTGS — Real Time Gross Settlement
- UPI — Unified Payments Interface
- PPI — Prepaid Payment Instrument
- And more...

### To Add New Acronyms

Edit `preprocessing/query_expander.py` and add to `ACRONYM_MAP`:

```python
ACRONYM_MAP = {
    "RBI": "Reserve Bank of India",
    "YOUR_ACRONYM": "Full expansion here",
}
```

---

## Feature 2: Query Rewriting

**File:** `preprocessing/query_rewriter.py`

### Purpose

Rewrites user queries to add context and explicit retrieval instructions, improving relevance.

### How It Works

```python
from preprocessing.query_rewriter import rewrite_query

query = "What is RBI (Reserve Bank of India)?"
rewritten = rewrite_query(query, add_context=True)
# Output: "What is RBI (Reserve Bank of India)?
#          Provide a clear definition and explain
#          the key role in financial/banking context."
```

### Rewriting Rules

- **"What is X?"** → Adds definition and role context
- **"Who is X?"** → Adds explanation context
- **"How does X?"** → Adds regulatory context
- **"Explain X"** → Adds structured explanation request
- Default → Adds comprehensive explanation request

### Disable Context Addition

```python
rewritten = rewrite_query(query, add_context=False)
```

---

## Feature 3: Semantic Chunking

**File:** `ingestion/semantic_chunker.py`

### Purpose

Chunks documents using sentence boundaries rather than fixed token counts, preserving semantic coherence.

### How It Works

```python
from ingestion.semantic_chunker import semantic_chunk

text = "The RBI is the central bank... GST is a tax..."
chunks = semantic_chunk(text, max_chunk_tokens=300, overlap_tokens=50)
# Returns list of semantically coherent chunks
```

### Parameters

- `max_chunk_tokens=300` — Target tokens per chunk
- `overlap_tokens=50` — Tokens to overlap between chunks
- `min_chunk_tokens=50` — Minimum tokens per chunk (avoids tiny chunks)

### Integration with Ingestion

When re-ingesting documents, use semantic chunker:

```python
from ingestion.semantic_chunker import semantic_chunk

# During document ingestion:
chunks = semantic_chunk(document_text, max_chunk_tokens=300, overlap_tokens=50)

# Save chunks with metadata:
for chunk in chunks:
    # ... embed, index, save
```

---

## Feature 4: Hybrid Retrieval Scoring

**File:** `retrieval/hybrid/hybrid_retriever.py`

### Purpose

Combines BM25 (keyword) and vector (semantic) search with configurable weights and title boosting.

### How It Works

```python
from retrieval.hybrid.hybrid_retriever import HybridRetriever

retriever = HybridRetriever()

# Internally runs:
# 1. Acronym expansion
# 2. Query rewriting
# 3. Vector search (embedding-based)
# 4. BM25 search (keyword-based)
# 5. Score normalization & combination
# 6. Title/heading boost
# 7. De-duplication and sorting

results = retriever.retrieve("What is RBI?", top_k=5)
```

### Score Combination

```
combined_score = (vector_score × HYBRID_VECTOR_WEIGHT) +
                 (bm25_score × HYBRID_BM25_WEIGHT) +
                 heading_boost
```

### Configurable Weights

Set via environment variables (before retriever initialization):

```bash
# 60% vector, 40% BM25 (default)
set HYBRID_VECTOR_WEIGHT=0.6
set HYBRID_BM25_WEIGHT=0.4

# Or tune for your use case:
set HYBRID_VECTOR_WEIGHT=0.5
set HYBRID_BM25_WEIGHT=0.5
```

### Title/Heading Boost

Chunks containing heading keywords get a +0.15 score boost:

- "Reserve Bank of India"
- "About RBI"
- "Introduction"
- "Overview"
- "Summary"

Edit the `heading_keywords` list in `HybridRetriever.__init__()` to customize.

---

## Integration with FastAPI

The retrieval improvements are transparently integrated into the existing `/query` endpoint.

### Current Flow

```python
# api/main.py - /query endpoint

@app.post("/query", response_model=QueryResponse)
async def query(req: QueryRequest):
    # Get retriever (singleton, lazily initialized)
    retriever = get_retriever()  # Returns HybridRetriever with preprocessing

    # Retrieve (runs full pipeline internally)
    docs = await asyncio.to_thread(retriever.retrieve, req.q, req.top_k)

    # Filter low-scoring chunks
    filtered_docs = _filter_low_scoring_chunks(docs, min_score=0.25)

    # Rerank
    reranker = get_reranker()
    ranked = await asyncio.to_thread(reranker.rerank, req.q, filtered_docs)

    # Generate
    generator = get_generator()
    answer = await asyncio.to_thread(generator.generate, req.q, ranked)

    return QueryResponse(answer=answer, sources=sources, results=ranked)
```

### No Changes Required to API

The improvements are automatically applied because `HybridRetriever` now handles preprocessing internally.

---

## Testing and Validation

### Run Test Suite

```bash
cd C:\Users\Afzal Ahamed A\ContextForge\ContextForge
python test_retrieval_improvements.py
```

### Test Queries

The test suite validates with:

- "What is RBI?"
- "What is GST?"
- "What is BSBDA?"
- "Explain KYC requirements"
- "How does NEFT work?"

### Expected Behavior

1. ✅ Acronyms are expanded inline
2. ✅ Queries are rewritten with context
3. ✅ Chunks preserve sentence boundaries
4. ✅ Hybrid retrieval returns merged+scored results
5. ✅ Generator produces grounded answers from context

---

## Performance Tuning

### 1. Adjust Hybrid Weights

```bash
# More vector search (semantic) focused:
set HYBRID_VECTOR_WEIGHT=0.7
set HYBRID_BM25_WEIGHT=0.3

# More BM25 (keyword) focused:
set HYBRID_VECTOR_WEIGHT=0.4
set HYBRID_BM25_WEIGHT=0.6

# Equal weight:
set HYBRID_VECTOR_WEIGHT=0.5
set HYBRID_BM25_WEIGHT=0.5
```

### 2. Adjust Chunking Parameters

When re-ingesting documents:

```python
# Larger chunks (more context, fewer chunks):
chunks = semantic_chunk(text, max_chunk_tokens=500, overlap_tokens=100)

# Smaller chunks (more granular retrieval):
chunks = semantic_chunk(text, max_chunk_tokens=150, overlap_tokens=25)
```

### 3. Adjust Answer Token Reserve

```bash
# More tokens for longer answers:
set GEN_ANSWER_TOKENS=200

# Fewer tokens (shorter answers):
set GEN_ANSWER_TOKENS=100
```

### 4. Add More Acronyms

Edit `preprocessing/query_expander.py` ACRONYM_MAP to include domain-specific acronyms.

---

## Debugging and Logging

Enable detailed logging during development:

```bash
set GEN_DEBUG=1
python test_retrieval_improvements.py
```

This will log:

- Acronym expansions
- Query rewriting transformations
- Retrieval pipeline steps
- Score normalizations and combinations
- Final merged results

---

## File Structure

```
ContextForge/
├── preprocessing/
│   ├── __init__.py
│   ├── query_expander.py      # Acronym expansion
│   └── query_rewriter.py       # Query enhancement
├── ingestion/
│   ├── semantic_chunker.py     # Semantic chunking
│   └── chunking/
│       └── chunker.py          # Original chunker (legacy)
├── retrieval/
│   ├── hybrid/
│   │   ├── hybrid_retriever.py # Unified retrieval + preprocessing
│   │   └── bm25_index.py       # BM25 index (updated with retrieval_type)
│   ├── search/
│   │   └── retriever.py        # Vector retrieval
│   └── embedding/
│       └── embedder.py         # Embedding model
├── api/
│   └── main.py                 # FastAPI (unchanged, uses new retriever)
└── test_retrieval_improvements.py  # End-to-end test suite
```

---

## Production Deployment Checklist

- [ ] All acronyms relevant to your domain are in `ACRONYM_MAP`
- [ ] Heading keywords are tuned for your documents
- [ ] Hybrid weights are optimized for your corpus
- [ ] Chunking parameters are tested on sample documents
- [ ] Debug logging (GEN_DEBUG) is disabled in production
- [ ] Test suite passes with your specific data
- [ ] Indices are rebuilt with semantic chunker (if re-ingesting)

---

## Backward Compatibility

All improvements are backward compatible:

- Existing API endpoints work without changes
- HybridRetriever is a drop-in replacement for previous retriever
- Test suite confirms no breaking changes

---

## Future Enhancements

Potential improvements for next iterations:

1. Multi-language acronym expansion
2. Dynamic acronym learning from documents
3. Query rewriting with LLM-based suggestions
4. Contextual chunking based on document type
5. Cross-lingual hybrid retrieval
6. Learning-to-rank for score combination
7. Cached embeddings for faster retrieval

---

## Support and Debugging

### Issue: Low retrieval quality for specific queries

**Solution:**

1. Check if relevant acronyms are in `ACRONYM_MAP`
2. Review query rewriting output (enable GEN_DEBUG)
3. Adjust hybrid weights to favor vector or keyword search
4. Check if documents contain answer (verify in raw chunks)

### Issue: Too many irrelevant results

**Solution:**

1. Increase heading boost weight
2. Adjust `_filter_low_scoring_chunks` threshold in api/main.py
3. Re-chunk documents with smaller max_chunk_tokens
4. Add more specific reranking logic

### Issue: Generator returns "UNKNOWN"

**Solution:**

1. Verify retrieval is working (check retrieved docs in logs)
2. Increase GEN_ANSWER_TOKENS if context is large
3. Use larger generator model (flan-t5-base or larger)
4. Check prompt_template.py for instruction clarity
