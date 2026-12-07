import glob
import os
import subprocess
import sys

from src.utils.config import CORPUS_DIR, INDEX_DIR, OUTPUT_DIR

# (data that must exist, module that creates it), in the order they run
SETUP_STEPS = [
    (os.path.join(CORPUS_DIR, "*.jsonl"), "src.ingestion.ingest"),
    (os.path.join(INDEX_DIR, "bm25"), "src.retrieval.build_index"),
    (os.path.join(OUTPUT_DIR, "embeddings.npy"), "src.processing.embed"),
    (os.path.join(OUTPUT_DIR, "topics.json"), "src.postprocessing.cluster"),
    (os.path.join(OUTPUT_DIR, "sentiment.json"), "src.postprocessing.sentiment"),
]


def setup() -> None:
    """Run each data-building step whose output is missing.
    
    Returns:
        None
    """
    for output, module in SETUP_STEPS:
        if glob.glob(output):
            continue
        print(f"Missing {output}, running {module}")
        subprocess.run([sys.executable, "-m", module], check=True)


if __name__ == "__main__":
    setup()
