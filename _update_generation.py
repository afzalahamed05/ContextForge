code = '''from generation.prompt_template import build_prompt


class Generator:

    def __init__(self, model_name: str = "google/flan-t5-small"):
        self.model_name = model_name
        self.llm = None

    def _load_model(self):
        if self.llm is None:
            from transformers import pipeline
            print(f"Loading generation model: {self.model_name}")
            self.llm = pipeline(
                "text-generation",
                model=self.model_name
            )

    def generate(self, query, docs):
        """Generate answer from query and docs, with strict output extraction."""

        self._load_model()

        contexts = [d["text"] for d in docs]

        prompt = build_prompt(query, contexts)

        # Add stop tokens and enforce output limit
        output = self.llm(
            prompt,
            max_new_tokens=150,
            do_sample=False,
            # Stop sequences to prevent instruction repetition
            eos_token_id=self.llm.model.config.eos_token_id,
        )

        full_text = output[0]["generated_text"]

        # Extract answer after "Answer:" marker (Fix #1: Post-processing)
        answer_text = self._extract_answer(full_text, prompt)

        return answer_text

    def _extract_answer(self, full_text: str, prompt: str) -> str:
        """Extract only the answer portion after the prompt."""
        # Find where the prompt ends
        prompt_end_marker = "Answer:"

        if prompt_end_marker in full_text:
            # Split on "Answer:" and take everything after
            parts = full_text.split(prompt_end_marker, 1)
            if len(parts) > 1:
                answer = parts[1].strip()
                # Clean up any trailing instruction text that model might add
                answer = self._strip_instruction_artifacts(answer)
                return answer if answer else "No answer generated"

        # Fallback: return last paragraph if marker not found
        paragraphs = full_text.strip().split("\\n")
        if paragraphs:
            return paragraphs[-1].strip()

        return "No answer generated"

    def _strip_instruction_artifacts(self, text: str) -> str:
        """Remove repeated instructions or common hallucination patterns."""
        # Stop at common instruction markers
        stop_phrases = [
            "You are",
            "Context:",
            "Question:",
            "Answer again:",
            "Based on the context",
        ]

        for phrase in stop_phrases:
            if phrase in text:
                # Keep only content before the phrase
                text = text.split(phrase)[0].strip()

        return text.strip()
'''

with open('generation/generation.py', 'w') as f:
    f.write(code)
print("✓ generation.py updated with fixes #1, #2, #3")
