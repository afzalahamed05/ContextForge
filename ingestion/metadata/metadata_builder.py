from datetime import datetime
from langdetect import detect
import hashlib

def build_metadata(text, doc_name, page, source_type):

    try:
        lang = detect(text)
    except:
        lang = "unknown"

    return {
        "doc_name": doc_name,
        "page_no": page,
        "source_type": source_type,
        "ingestion_date": str(datetime.now()),
        "language": lang,
        "hash": hashlib.md5(text.encode()).hexdigest()
    }
