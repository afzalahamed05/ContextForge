from generation.prompt_template import build_prompt
import logging
import os

logger = logging.getLogger(__name__)


class Generator:

    def __init__(self, model_name: str = "google/flan-t5-small"):
        self.model_name = model_name
        self.llm = None
        self.debug = os.getenv("GEN_DEBUG", "0") == "1"

        # FLAN-T5 has small context → limit retrieved chunks
        self.max_context_docs = int(os.getenv("GEN_MAX_DOCS", "2"))

    # ---------------------------
    # MODEL LOADING
    # ---------------------------
    def _load_model(self):
        if self.llm is None:
            from transformers import pipeline

            logger.info("Loading generation model: %s", self.model_name)
            # Prefer seq2seq pipeline name when available; fall back to text-generation
            try:
                self.llm = pipeline(
                    "text2text-generation",
                    model=self.model_name,
                )
            except KeyError:
                logger.warning("'text2text-generation' pipeline not supported; falling back to 'text-generation'")
                # Some transformers versions don't support text2text-generation
                # and T5 models are not compatible with the causal text-generation pipeline.
                # As a robust fallback, instantiate a minimal seq2seq runner using
                # AutoTokenizer + AutoModelForSeq2SeqLM to provide a stable __call__.
                try:
                    from transformers import AutoTokenizer, AutoModelForSeq2SeqLM

                    tokenizer = AutoTokenizer.from_pretrained(self.model_name)
                    model = AutoModelForSeq2SeqLM.from_pretrained(self.model_name)

                    class Seq2SeqWrapper:
                        def __init__(self, model, tokenizer):
                            self.model = model
                            self.tokenizer = tokenizer

                        def __call__(self, prompt, **kwargs):
                            inputs = self.tokenizer(prompt, return_tensors="pt", truncation=True)
                            gen = self.model.generate(**inputs, **{k: v for k, v in kwargs.items() if v is not None})
                            text = self.tokenizer.decode(gen[0], skip_special_tokens=True)
                            return [{"generated_text": text}]

                    self.llm = Seq2SeqWrapper(model, tokenizer)
                except Exception:
                    # Last resort: try causal text-generation even though it may not work well
                    logger.warning("Falling back to causal 'text-generation' pipeline (may be incompatible with T5 models)")
                    self.llm = pipeline(
                        "text-generation",
                        model=self.model_name,
                    )

    # ---------------------------
    # MAIN GENERATION
    # ---------------------------
    def generate(self, query, docs):
        """
        Generate grounded answer using retrieved documents.

        Returns:
            Clean answer string OR "UNKNOWN"
        """

        self._load_model()

        # Token-budgeted context trimming (preferred over doc-count)
        contexts = [d.get("text", "") for d in docs]

        try:
            tokenizer = getattr(self.llm, "tokenizer", None)
            model_max = getattr(tokenizer, "model_max_length", None) or 512
            reserve_for_answer = int(os.getenv("GEN_ANSWER_TOKENS", "128"))
            allowed_input = max(64, model_max - reserve_for_answer)

            kept_contexts = []
            used_tokens = 0
            for c in contexts:
                ids = tokenizer.encode(c, add_special_tokens=False)
                l = len(ids)
                if used_tokens + l <= allowed_input:
                    kept_contexts.append(c)
                    used_tokens += l
                else:
                    remaining = allowed_input - used_tokens
                    if remaining > 8:
                        short_ids = ids[:remaining]
                        short_text = tokenizer.decode(short_ids, skip_special_tokens=True)
                        kept_contexts.append(short_text)
                        used_tokens += len(short_ids)
                    break

            contexts = kept_contexts
        except Exception:
            # If tokenizer not available, fall back to doc-count based limit
            contexts = contexts[: self.max_context_docs]

        prompt = build_prompt(query, contexts)

        if self.debug:
            logger.debug("Prompt sent to LLM:\n%s", prompt)

        try:
            output = self.llm(
                prompt,
                max_new_tokens=128,
                do_sample=False,
                temperature=0.0,
            )
        except Exception as e:
            logger.exception("Generation failed: %s", str(e))
            return "UNKNOWN"

        # ---------------------------
        # SAFE OUTPUT EXTRACTION
        # ---------------------------
        answer = self._safe_extract(output)

        if self.debug:
            logger.debug("Final extracted answer:\n%s", answer)

        if not answer:
            return "UNKNOWN"

        return answer

    # ---------------------------
    # SAFE EXTRACTION
    # ---------------------------
    def _safe_extract(self, output):
        """
        Extract generated text safely across transformers versions.
        """

        if not output:
            return ""

        # HF text2text typically returns [{'generated_text': '...'}]
        if self.debug:
            logger.debug("Raw pipeline output object: %s", output)

        item = output[0] if isinstance(output, (list, tuple)) and output else output

        text = ""
        try:
            if isinstance(item, dict):
                text = item.get("generated_text") or item.get("text") or item.get("summary_text") or ""
            else:
                text = str(item)
        except Exception:
            text = ""

        cleaned = self._post_clean(text)

        # Note: any detailed prompt/token telemetry is handled in `generate`,
        # where we have direct access to the tokenizer and prompt context.
        # Here we simply return the cleaned text to avoid referencing
        # out-of-scope variables.
        return cleaned.strip()

    # ---------------------------
    # POST CLEANING
    # ---------------------------
    def _post_clean(self, text):
        """
        Remove accidental instruction echo and artifacts.
        Designed to be SAFE and non-destructive.
        """

        if not text:
            return ""

        # Remove accidental prompt bleed
        bad_markers = [
            "You are a compliance assistant",
            "Context:",
            "Question:",
            "Answer:",
        ]

        for marker in bad_markers:
            if marker in text:
                parts = text.split(marker)
                text = parts[-1].strip()

        return text.strip()
