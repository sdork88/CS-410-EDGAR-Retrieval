#  loads pre-trained models that turn text into numbers.
import os

import numpy as np
from sentence_transformers import SentenceTransformer

from src.postprocessing.cluster import load_docs
from src.utils.config import OUTPUT_DIR

# Load a small, free embedding model.
# It turns any piece of text into a list of 384 numbers.
# Texts with similar meaning get similar numbers.
model = SentenceTransformer("all-MiniLM-L6-v2")

def embed(text: str):
 # text can be ONE string ("oil prices fell")
    # or a LIST of strings (all the chunks from ingest.py)
    #
    # normalize_embeddings=True scales every vector to length 1.
    # That way, the dot product of two vectors = how similar they are
    # (1 = same meaning, 0 = unrelated). The retriever can use this.


    # The model always expects a list, so wrap a single string in one
    if isinstance(text, str):
        embeddings = model.encode([text], normalize_embeddings=True)
        return embeddings[0]  # one string -> one vector of 384 

    embeddings = model.encode(text, normalize_embeddings=True)
    return embeddings # list of N strings -> N vectors (N x 384)
    
    
    
    
    
    
    return embeddings

if __name__ == "__main__":
    # python -m src.processing.embed  -> OUTPUT_DIR/embeddings.npy (one row per corpus chunk)
    path = os.path.join(OUTPUT_DIR, "embeddings.npy")
    if os.path.exists(path):
        raise SystemExit(f"{path} exists, skipping")
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    np.save(path, embed([d["contents"] for d in load_docs()]))
