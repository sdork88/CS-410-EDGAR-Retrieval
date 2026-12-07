import os
import tkinter as tk
from functools import partial

from src.utils.config import INDEX_DIR, K, K1, B, OUTPUT_DIR
from src.retrieval.retriever import Retriever
from src.postprocessing.sentiment import load_sentiment_records, plot_sentiment_for_results
from src.postprocessing.cluster import load_topic_records, plot_topics_for_results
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

    topic_records = load_topic_records()
    sentiment_records = load_sentiment_records()

    analysis_functions = {
        "Topics 2D": partial(plot_topics_for_results, records = topic_records, dims = 2),
        "Topics 3D": partial(plot_topics_for_results, records = topic_records, dims = 3),
        "Sentiment by topic": partial(plot_sentiment_for_results, topic_records = topic_records,
                                    sentiment_records = sentiment_records, group_by = "topic"),
        "Sentiment by industry": partial(plot_sentiment_for_results, topic_records = topic_records,
                                        sentiment_records = sentiment_records, group_by = "industry"),
    }

    root = tk.Tk()
    SECSearchApp(root, search_functions, analysis_functions)
    root.mainloop()


if __name__ == "__main__":
    main()