from langchain_core.retrievers import BaseRetriever
from pyserini.search.lucene import LuceneSearcher
import json

class Retriever:

    def __init__(self, index_dir: str, k: int, k1: float, b: floaT):
        self.index_dir = index_dir
        self.k = k
        self.k1 = k1
        self.b = b
        self.bm25_searcher = LuceneSearcher(self.index_dir)
        self.bm25_searcher.set_bm25(self.k1, self.b)

    def bm25_retrieve(self, query: str) -> list[dict]:
        """Retrieve the top-k chunks for a query using BM25.

        Args:
            query (str): Free-text query.

        Returns:
            list[dict]: List of dicts with id, score, contents, company, industry and year.
        """

        hits = self.bm25_searcher.search(query, k=self.k)
        results = []
        for hit in hits:
            doc = json.loads(self.bm25_searcher.doc(hit.docid).raw())
            doc["score"] = hit.score
            results.append(doc)

        return results
    
    def semantic_retrieve(self, query: str):
        # TODo
        return results

    def hybrid_retrieve(self, query: str):
        print(f"Hybrid retrieval for query: {query}")
        return results
