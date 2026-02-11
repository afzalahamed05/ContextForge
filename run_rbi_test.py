import logging
import pprint

from api import main as api_main

from retrieval.definition_boost import boost_definition_chunks
from retrieval.context_filter import filter_relevant_chunks
from generation.grounding_validator import validate_answer_grounding

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def run_test():
    tests = [
        "What is RBI?",
        "What is Agency Commission?",
    ]

    retriever = api_main.get_retriever()
    reranker = api_main.get_reranker()
    generator = api_main.get_generator()

    for q in tests:
        logger.info("Starting RBI pipeline test for query: %s", q)

        docs = retriever.retrieve(q, 5)
        logger.info("Retrieved %d docs", len(docs))

        docs = boost_definition_chunks(docs)
        logger.info("After definition boost: top score=%.3f", docs[0].get("score", 0) if docs else 0)

        docs = filter_relevant_chunks(q, docs, threshold=0.35)
        logger.info("After context filtering: %d docs", len(docs))

        # Use internal low-score filter if available
        filtered = api_main._filter_low_scoring_chunks(docs, min_score=0.25)
        logger.info("After low-score filtering: %d docs", len(filtered))

        ranked = reranker.rerank(q, filtered)
        logger.info("After reranking: %d docs", len(ranked))

        answer = generator.generate(q, ranked)
        logger.info("Generator produced answer: %s", answer)

        validated = validate_answer_grounding(answer, ranked)
        logger.info("Grounding validation result: %s", validated)

        # Definition intent detection + validators
        is_def = False
        try:
            from preprocessing.query_intent import detect_definition_query

            is_def = detect_definition_query(q)
            logger.info("Is definition query: %s", is_def)
        except Exception:
            logger.exception("Intent detection failed")

        final_answer = validated

        if is_def and final_answer != "UNKNOWN":
            try:
                from generation.entity_validator import validate_entity_presence
                from generation.answer_structure_validator import validate_definition_structure
                from generation.answer_length_validator import validate_answer_length
                from generation.definition_rewriter import rewrite_definition

                # extract entity
                entity = q.lower()
                for p in ["what is", "define", "meaning of", "full form of", "what does"]:
                    if p in entity:
                        entity = entity.replace(p, "")
                entity = entity.strip().strip("? ")

                if not validate_entity_presence(final_answer, entity):
                    logger.info("Entity not present; rewriting")
                    final_answer = rewrite_definition(entity, final_answer)

                if not validate_definition_structure(final_answer, entity):
                    logger.info("Bad structure; rewriting")
                    final_answer = rewrite_definition(entity, final_answer)

                if not validate_answer_length(final_answer):
                    logger.info("Answer too short; marking UNKNOWN")
                    final_answer = "UNKNOWN"
            except Exception:
                logger.exception("Definition post-processing failed")
                final_answer = "UNKNOWN"

        print("\nFINAL OUTPUT:\n")
        pprint.pprint({"query": q, "answer": final_answer, "raw_answer": answer, "sources": [d.get("metadata", {}).get("doc_name") for d in ranked]})


if __name__ == "__main__":
    run_test()
