import os
import sys
from pathlib import Path

# Add the current directory to the path if pipeline.py is in the same folder
current_dir = str(Path(__file__).parent)
if current_dir not in sys.path:
    sys.path.insert(0, current_dir)

from pipeline import process_pdf

RAW_DIR = "data/raw"

for file in os.listdir(RAW_DIR):

    if file.lower().endswith(".pdf"):
        path = os.path.join(RAW_DIR, file)
        print(f"Processing {file}")
        process_pdf(path)
