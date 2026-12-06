#  loads pre-trained models that turn text into numbers.
import os

import numpy as np
from sentence_transformers import SentenceTransformer

from src.utils.config import OUTPUT_DIR
from src.utils.corpus import load_docs

# Load a small, free embedding model.
# It turns any piece of text into a list of 384 numbers.
# Texts with similar meaning get similar numbers.
model = SentenceTransformer("all-MiniLM-L6-v2")

def embed(text: str | list[str]) -> np.ndarray:
    """Convert text into normalized sentence embeddings.

    Args:
        text (str | list[str]): One string or a list of strings.

    Returns:
        np.ndarray: A vector for a single string, or a matrix 
        for a list of N strings.
    """
    # The model always expects a list, so wrap a single string in one
    if isinstance(text, str):
        embeddings = model.encode([text], normalize_embeddings=True)
        return embeddings[0]  # one string -> one vector of 384 

    embeddings = model.encode(text, normalize_embeddings=True)
    return embeddings # list of N strings -> N vectors (N x 384)
    

if __name__ == "__main__":
    # python -m src.processing.embed  -> OUTPUT_DIR/embeddings.npy (one row per corpus chunk)
    path = os.path.join(OUTPUT_DIR, "embeddings.npy")
    if os.path.exists(path):
        raise SystemExit(f"{path} exists, skipping")
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    np.save(path, embed([d["contents"] for d in load_docs()]))
