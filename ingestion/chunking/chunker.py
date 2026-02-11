import re


def chunk_text(text, chunk_size_tokens=300, overlap_tokens=50):
    """Chunk text into ~chunk_size_tokens tokens with overlap, preserving paragraph boundaries.

    This uses a simple whitespace token approximation; for better fidelity, integrate a tokenizer.
    """

    paragraphs = [p.strip() for p in re.split(r"\n\s*\n", text) if p.strip()]

    chunks = []

    for para in paragraphs:
        words = para.split()
        if len(words) <= chunk_size_tokens:
            chunks.append(para)
            continue

        i = 0
        while i < len(words):
            chunk_words = words[i:i + chunk_size_tokens]
            chunk_text = " ".join(chunk_words)

            # Try to avoid cutting mid-sentence: if the chunk ends without sentence end, extend to next sentence end if available
            if i + chunk_size_tokens < len(words):
                tail = " ".join(words[i + chunk_size_tokens:i + chunk_size_tokens + 40])
                m = re.search(r"([\.\?!])(\s|$)", tail)
                if m:
                    # extend to end of this sentence within the small lookahead
                    extra = tail[: m.end()].strip()
                    chunk_text = (chunk_text + " " + extra).strip()

            chunks.append(chunk_text)

            i += chunk_size_tokens - overlap_tokens

    return chunks
