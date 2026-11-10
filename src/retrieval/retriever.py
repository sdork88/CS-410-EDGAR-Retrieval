


class Retriever:
    def __init__(self, index_dir: str, k: int):
        self.index_dir = index_dir
        self.k = k

    def bm25_retrieve(self, query: str):
        # TODo
        return results
    
    def semantic_retrieve(self, query: str):
        # TODo
        return results

    def hybrid_retrieve(self, query: str):
        print(f"Hybrid retrieval for query: {query}")
        return results