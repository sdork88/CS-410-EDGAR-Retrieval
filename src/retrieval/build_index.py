import os
import sys
import subprocess

from src.utils.config import CORPUS_DIR, INDEX_DIR

def build_bm25_index(input_dir: str, index_dir: str):
    """Build a Lucene BM25 index with Pyserini from a folder of JSONL files.

    Args:
        corpus_dir: Folder containing the .jsonl files (id + contents fields).
        index_dir: Root folder for indexes; the index is saved in index_dir/bm25.
        threads: Number of indexing threads.

    Returns:
        Path of the created BM25 index.
    """
    if os.path.exists(index_dir) and os.listdir(index_dir):
        print(f"Index already exists at {index_dir}. Skipping index building.")
        return

    cmd = [
        sys.executable, "-m", "pyserini.index.lucene",
        "--collection", "JsonCollection",
        "--input", input_dir,
        "--index", index_dir,
        "--generator", "DefaultLuceneDocumentGenerator",
        "--threads", "1",
        "--storePositions", "--storeDocvectors", "--storeRaw",
    ]

    print("Building index...")
    subprocess.run(cmd, check=True)
    print(f"Index built successfully at {index_dir}")


if __name__ == "__main__":
    # python -m src.retrieval.build_index
    build_bm25_index(CORPUS_DIR, os.path.join(INDEX_DIR, "bm25"))
