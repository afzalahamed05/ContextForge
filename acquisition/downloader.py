import os
import time
import requests
from tqdm import tqdm
from tenacity import retry, stop_after_attempt, wait_fixed
from urllib.parse import urlparse

from acquisition.validators import (
    file_hash,
    check_duplicate,
    register_file,
    generate_versioned_filename
)

RAW_DIR = "data/raw"

HEADERS = {
    "User-Agent": "ContextForge Compliance Research Bot"
}

os.makedirs(RAW_DIR, exist_ok=True)


def filename_from_url(url):
    parsed = urlparse(url)
    name = os.path.basename(parsed.path)

    if not name.endswith(".pdf"):
        name += ".pdf"

    return name


@retry(stop=stop_after_attempt(3), wait=wait_fixed(3))
def download_file(url, source_name):

    try:
        r = requests.get(url, headers=HEADERS, stream=True, timeout=30)
        r.raise_for_status()
    except Exception as e:
        print(f"[DOWNLOAD FAILED] {url} -> {e}")
        return

    filename = filename_from_url(url)
    save_path = os.path.join(RAW_DIR, filename)

    save_path = generate_versioned_filename(save_path)

    total_size = int(r.headers.get("content-length", 0))

    with open(save_path, "wb") as f, tqdm(
        desc=filename,
        total=total_size,
        unit="B",
        unit_scale=True
    ) as bar:

        for chunk in r.iter_content(8192):
            if chunk:
                f.write(chunk)
                bar.update(len(chunk))

    # Duplicate check
    h = file_hash(save_path)

    if check_duplicate(h, source_name):
        print(f"[DUPLICATE] Removing {save_path}")
        os.remove(save_path)
        return

    register_file(source_name, url, save_path, h)

    print(f"[SAVED] {save_path}")

    time.sleep(2)
