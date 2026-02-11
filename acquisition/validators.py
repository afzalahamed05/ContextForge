import hashlib
import json
import os
from datetime import datetime

REGISTRY_PATH = "data/logs/source_registry.json"


def ensure_registry():
    os.makedirs("data/logs", exist_ok=True)

    if not os.path.exists(REGISTRY_PATH):
        with open(REGISTRY_PATH, "w") as f:
            json.dump({}, f)


def load_registry():
    ensure_registry()
    with open(REGISTRY_PATH, "r") as f:
        return json.load(f)


def save_registry(registry):
    with open(REGISTRY_PATH, "w") as f:
        json.dump(registry, f, indent=2)


def file_hash(path):
    h = hashlib.md5()

    with open(path, "rb") as f:
        while chunk := f.read(8192):
            h.update(chunk)

    return h.hexdigest()


def check_duplicate(file_hash_value, source_name):
    registry = load_registry()

    if source_name in registry:
        for record in registry[source_name]:
            if record["hash"] == file_hash_value:
                return True

    return False


def register_file(source_name, url, path, file_hash_value):

    registry = load_registry()

    if source_name not in registry:
        registry[source_name] = []

    registry[source_name].append({
        "url": url,
        "file_path": path,
        "hash": file_hash_value,
        "timestamp": str(datetime.now())
    })

    save_registry(registry)


def generate_versioned_filename(path):

    if not os.path.exists(path):
        return path

    base, ext = os.path.splitext(path)

    version = 2
    while True:
        new_path = f"{base}_v{version}{ext}"
        if not os.path.exists(new_path):
            return new_path
        version += 1
