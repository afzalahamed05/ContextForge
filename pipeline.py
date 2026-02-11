import os
import json
from ingestion.parser.pdf_parser import PDFParser
from ingestion.cleaner.text_cleaner import clean_text
from ingestion.chunking.chunker import chunk_text
from ingestion.metadata.metadata_builder import build_metadata

RAW_DIR = "data/raw"
OUTPUT_FILE = "data/processed/chunks.jsonl"

parser = PDFParser()

def process_pdf(file_path):

    doc_name = os.path.basename(file_path)

    blocks = parser.parse(file_path)

    with open(OUTPUT_FILE, "a", encoding="utf-8") as out:

        for block in blocks:

            cleaned = clean_text(block["text"])

            chunks = chunk_text(cleaned)

            for chunk in chunks:

                metadata = build_metadata(
                    chunk,
                    doc_name,
                    block["page"],
                    "pdf"
                )

                record = {
                    "text": chunk,
                    "metadata": metadata
                }

                out.write(json.dumps(record, ensure_ascii=False) + "\n")
