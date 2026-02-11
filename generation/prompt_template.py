def build_prompt(query, contexts):

    context_block = "\n\n".join(contexts)

    prompt = f"""
You are a compliance assistant.

Use ONLY the provided context to answer.

If answer is not found, reply with UNKNOWN.

Context:
{context_block}

Question:
{query}

Answer:
"""

    return prompt.strip()
