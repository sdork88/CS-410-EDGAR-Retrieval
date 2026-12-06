import os
import tkinter as tk

from src.utils.config import INDEX_DIR, K, K1, B
from src.retrieval.retriever import Retriever
from src.ui.app import SECSearchApp
from setup import setup


def main() -> None:
    """Run all the setup, load the retriever once, connect it to the UI and open the window.

    Returns:
        None: Blocks until the window is closed.
    """

    setup()
    retriever = Retriever(os.path.join(INDEX_DIR, "bm25"), K, K1, B)

    # Dropdown label -> function that runs it
    search_functions = {
        "BM25": retriever.bm25_retrieve,
        "Semantic": retriever.semantic_retrieve,
        "Hybrid": retriever.hybrid_retrieve,
    }

    root = tk.Tk()
    SECSearchApp(root, search_functions)
    root.mainloop()


if __name__ == "__main__":
    main()