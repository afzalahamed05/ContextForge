"""
End-to-end test script for retrieval improvements.

Tests the complete pipeline:
1. Acronym expansion
2. Query rewriting
3. Semantic chunking
4. Hybrid retrieval
5. Generation with improved context
"""

import os
import sys
import logging

# Setup logging
logging.basicConfig(
    level=logging.DEBUG,
    format='%(levelname)s | %(name)s | %(message)s'
)
logger = logging.getLogger(__name__)

# Test queries covering the required acronyms
TEST_QUERIES = [
    "What is RBI?",
    "What is GST?",
    "What is BSBDA?",
    "Explain KYC requirements",
    "How does NEFT work?",
]


def test_acronym_expansion():
    """Test acronym expansion module."""
    print("\n" + "="*80)
    print("TEST 1: ACRONYM EXPANSION")
    print("="*80)

    from preprocessing.query_expander import expand_acronyms

    for query in TEST_QUERIES[:3]:
        expanded = expand_acronyms(query)
        print(f"Original:  {query}")
        print(f"Expanded:  {expanded}")
        print()


def test_query_rewriting():
    """Test query rewriting module."""
    print("\n" + "="*80)
    print("TEST 2: QUERY REWRITING")
    print("="*80)

    from preprocessing.query_expander import expand_acronyms
    from preprocessing.query_rewriter import rewrite_query

    for query in TEST_QUERIES[:3]:
        expanded = expand_acronyms(query)
        rewritten = rewrite_query(expanded)
        print(f"Original:   {query}")
        print(f"Expanded:   {expanded}")
        print(f"Rewritten:  {rewritten}")
        print()


def test_semantic_chunking():
    """Test semantic chunking module."""
    print("\n" + "="*80)
    print("TEST 3: SEMANTIC CHUNKING")
    print("="*80)

    from ingestion.semantic_chunker import semantic_chunk

    sample_text = """
    The Reserve Bank of India (RBI) is the central bank of India. 
    It was established on 1 April 1935. The RBI is responsible for 
    formulating monetary policy, regulating and supervising banking 
    institutions, and maintaining financial stability.
    
    The Goods and Services Tax (GST) is an indirect tax in India. 
    It was introduced on 1 July 2017, subsuing the earlier taxes like 
    Value Added Tax (VAT), Central Sales Tax (CST), and various other 
    state and central taxes.
    
    Basic Savings Bank Deposit Account (BSBDA) is a simplified savings 
    account offered by banks. It has minimal balance requirements and 
    limited features. BSBDA accounts are mainly aimed at providing basic 
    banking services to common people.
    """

    chunks = semantic_chunk(sample_text, max_chunk_tokens=50, overlap_tokens=10)
    print(f"Total chunks: {len(chunks)}")
    for i, chunk in enumerate(chunks):
        token_count = len(chunk.split())
        print(f"\nChunk {i+1} ({token_count} tokens):")
        print(f"  {chunk[:100]}...")


def test_hybrid_retrieval():
    """Test hybrid retrieval with preprocessing pipeline."""
    print("\n" + "="*80)
    print("TEST 4: HYBRID RETRIEVAL WITH PREPROCESSING")
    print("="*80)

    try:
        from retrieval.hybrid.hybrid_retriever import HybridRetriever

        retriever = HybridRetriever()
        print("✓ HybridRetriever initialized successfully")

        for query in TEST_QUERIES[:3]:
            print(f"\nQuery: {query}")
            try:
                results = retriever.retrieve(query, top_k=3)
                print(f"Retrieved {len(results)} results:")
                for i, result in enumerate(results):
                    print(f"  {i+1}. Score: {result.get('score', 0):.3f}")
                    doc_name = result.get('metadata', {}).get('doc_name', 'Unknown')
                    print(f"     Source: {doc_name}")
                    print(f"     Preview: {result.get('text', '')[:80]}...")
            except Exception as e:
                print(f"  ✗ Retrieval failed: {e}")

    except Exception as e:
        print(f"✗ HybridRetriever initialization failed: {e}")
        logger.exception("Error during hybrid retrieval test")


def test_end_to_end_generation():
    """Test complete pipeline: Query -> Preprocessing -> Retrieval -> Generation."""
    print("\n" + "="*80)
    print("TEST 5: END-TO-END GENERATION PIPELINE")
    print("="*80)

    try:
        from retrieval.hybrid.hybrid_retriever import HybridRetriever
        from generation.generation import Generator

        retriever = HybridRetriever()
        generator = Generator(model_name="google/flan-t5-small")

        for query in TEST_QUERIES[:2]:
            print(f"\n{'Query':<20}: {query}")
            try:
                # Retrieve context
                results = retriever.retrieve(query, top_k=3)
                print(f"{'Retrieved docs':<20}: {len(results)}")

                # Prepare context for generation
                if results:
                    docs = [
                        {'text': r.get('text', '')}
                        for r in results
                    ]
                    # Generate answer
                    answer = generator.generate(query, docs)
                    print(f"{'Generated answer':<20}: {answer}")
                else:
                    print("  No results retrieved")

            except Exception as e:
                print(f"  ✗ Pipeline failed: {e}")
                logger.exception(f"Error for query: {query}")

    except Exception as e:
        print(f"✗ End-to-end test failed: {e}")
        logger.exception("Error during end-to-end test")


def main():
    """Run all tests."""
    print("\n" + "█"*80)
    print("RETRIEVAL SYSTEM IMPROVEMENTS TEST SUITE")
    print("█"*80)

    try:
        test_acronym_expansion()
        test_query_rewriting()
        test_semantic_chunking()
        test_hybrid_retrieval()
        test_end_to_end_generation()

        print("\n" + "█"*80)
        print("✓ ALL TESTS COMPLETED")
        print("█"*80)

    except Exception as e:
        print(f"\n✗ TESTS FAILED: {e}")
        logger.exception("Fatal error in test suite")
        sys.exit(1)


if __name__ == "__main__":
    main()
