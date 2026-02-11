"""
Semantic chunking module for intelligent document segmentation.

This module provides sentence-aware chunking that preserves semantic boundaries
and produces better context for RAG systems.
"""

import logging
import re
from typing import List

logger = logging.getLogger(__name__)


def semantic_chunk(
    text: str,
    max_chunk_tokens: int = 300,
    overlap_tokens: int = 50,
    min_chunk_tokens: int = 50
) -> List[str]:
    """Chunk text using sentence boundaries for semantic coherence.

    This function:
    - Uses regex sentence splitting to preserve semantic boundaries
    - Maintains approximately max_chunk_tokens per chunk
    - Overlaps chunks by overlap_tokens to preserve context
    - Avoids creating very small chunks

    Args:
        text: Input text to chunk
        max_chunk_tokens: Target tokens per chunk (~300 is typical)
        overlap_tokens: Tokens to overlap between chunks (~50 for context)
        min_chunk_tokens: Minimum tokens per chunk (avoid tiny chunks)

    Returns:
        List of text chunks preserving sentence boundaries
    """

    if not text or not text.strip():
        return []

    # Split by common sentence endings, preserving the delimiter
    sentences = re.split(r'(?<=[.!?])\s+', text.strip())
    sentences = [s.strip() for s in sentences if s.strip()]

    if not sentences:
        return [text]

    chunks = []
    current_chunk = []
    current_tokens = 0

    for sentence in sentences:
        sentence_tokens = len(sentence.split())

        # If adding this sentence would exceed max, save current chunk and start new
        if current_tokens + sentence_tokens > max_chunk_tokens and current_chunk:
            chunk_text = " ".join(current_chunk)
            if len(chunk_text.split()) >= min_chunk_tokens:
                chunks.append(chunk_text)

            # Create overlap from the end of current chunk
            overlap_sentences = []
            overlap_count = 0
            for s in reversed(current_chunk):
                overlap_count += len(s.split())
                if overlap_count >= overlap_tokens:
                    overlap_sentences.insert(0, s)
                    break
                overlap_sentences.insert(0, s)

            current_chunk = overlap_sentences
            current_tokens = sum(len(s.split()) for s in current_chunk)

        current_chunk.append(sentence)
        current_tokens += sentence_tokens

    # Add final chunk
    if current_chunk:
        chunk_text = " ".join(current_chunk)
        if len(chunk_text.split()) >= min_chunk_tokens:
            chunks.append(chunk_text)

    logger.debug(
        f"Chunked text: {len(text)} chars -> {len(chunks)} chunks "
        f"(avg {len(text) // max(len(chunks), 1)} chars/chunk)"
    )

    return chunks
