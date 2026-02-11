import yaml
from pathlib import Path


def load_retrieval_config():
    # Resolve path relative to package to avoid depending on current working dir
    base = Path(__file__).resolve().parents[2]
    config_path = base / "config" / "retrieval_config.yaml"

    with open(config_path, "r", encoding="utf-8") as f:
        return yaml.safe_load(f)
