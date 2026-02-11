import json

def load_chunks(path="data/processed/chunks.jsonl"):

    texts = []
    metadata = []

    with open(path, "r", encoding="utf-8") as f:
        for line in f:
            record = json.loads(line)
            texts.append(record["text"])
            metadata.append(record["metadata"])

    return texts, metadata
