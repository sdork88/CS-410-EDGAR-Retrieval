import glob
import json
import os

from src.utils.config import CORPUS_DIR


def load_docs():
    # every chunk in the corpus: id, contents, company, industry, year
    docs = []
    for path in sorted(glob.glob(os.path.join(CORPUS_DIR, "*.jsonl"))):
        with open(path, encoding="utf-8") as f:
            docs += [json.loads(line) for line in f if line.strip()]
    return docs
