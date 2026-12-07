from langchain_core.retrievers import BaseRetriever
from pyserini.search.lucene import LuceneSearcher
import json
import os

import numpy as np

from src.processing.embed import embed
from src.utils.config import OUTPUT_DIR
from src.utils.corpus import load_docs

class Retriever:

    def __init__(self, index_dir: str, k: int, k1: float, b: float):
        self.index_dir = index_dir
        self.k = k
        self.k1 = k1
        self.b = b
        self.bm25_searcher = LuceneSearcher(self.index_dir)
        self.bm25_searcher.set_bm25(self.k1, self.b)
        self.load_dense()

    def load_dense(self) -> None:
        """Load the corpus chunks and their saved embeddings for semantic search.

        Embeddings are stored in the same order as the chunks returned by load_docs(),
        so row i of the embedding matrix belongs to chunk i.

        Returns:
            None
        """
        self.docs = load_docs()
        self.embeddings = np.load(os.path.join(OUTPUT_DIR, "embeddings.npy"))

    def bm25_retrieve(self, query: str, k: int | None = None) -> list[dict]:
        """Retrieve the top-k chunks for a query using BM25.

        Args:
            query (str): Free-text query.
            k (int): Number of results.

        Returns:
            list[dict]: List of dicts with id, score, contents, company, industry and year.
        """
        if not k:
            k = self.k

        hits = self.bm25_searcher.search(query, k=k)
        results = []
        for hit in hits:
            doc = json.loads(self.bm25_searcher.doc(hit.docid).raw())
            doc["score"] = hit.score
            results.append(doc)

        return results
    
    def semantic_retrieve(self, query: str, k: int | None = None) -> list[dict]:
        """Retrieve the top-k chunks for a query by embedding similarity.

        Args:
            query (str): Free-text query.
            k (int): Number of results.

        Returns:
            list[dict]: List of dicts with id, score, contents, company, industry and year,
                sorted from most to least similar.
        """
        if not k:
            k = self.k

        scores = self.embeddings @ embed(query) # this is equivilant to cosine similarity since teh vectors are normalized
        top = np.argsort(-scores)[:k]
        return [{**self.docs[i], "score": float(scores[i])} for i in top]

    def hybrid_retrieve(self, query: str, rrf_k: int = 60, k: int | None = None) -> list[dict]:
        """Combine BM25 and semantic results with reciprocal rank fusion.

        Args:
            query (str): Free-text query.
            rrf_k (int): Constant that controls how much top ranks outweigh lower ones.
            k (int): Number of results.

        Returns:
            list[dict]: List of dicts with id, score, contents, company, industry and year,
                sorted from highest to lowest fused score.
        """
        if not k:
            k = self.k

        fused = {}
        for results in (self.bm25_retrieve(query, k), self.semantic_retrieve(query, k)):
            for rank, doc in enumerate(results):
                entry = fused.setdefault(doc["id"], {**doc, "score": 0.0})
                entry["score"] += 1 / (rrf_k +rank + 1)
        return sorted(fused.values(), key=lambda d: -d["score"])[:k]