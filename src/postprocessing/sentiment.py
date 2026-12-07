import json
import os
import pandas as pd
import matplotlib
from matplotlib.figure import Figure

from textblob import TextBlob
from src.utils.config import OUTPUT_DIR
from src.utils.corpus import load_docs
from src.utils.plotting import attach_tooltip


SENTIMENT_FILE = os.path.join(OUTPUT_DIR, "sentiment.json")

def extract_sentiments(text: str) -> float:
    """Compute the sentiment polarity of a text with TextBlob.

    Args:
        text (str): Text to analyze.

    Returns:
        float: Polarity score.
    """  
    blob = TextBlob(text)
    return blob.sentiment.polarity

def build_sentiment_records(docs: list[dict]) -> list[dict]:
    """Compute the sentiment polarity of every chunk.

    Args:
        docs (list[dict]): Chunks as returned by load_docs().

    Returns:
        list[dict]: One dict per chunk with id, company, industry, year and sentiment.
    """
    return [{"id": d["id"], "company": d["company"], "industry": d["industry"],
             "year": d["year"], "sentiment": extract_sentiments(d["contents"])} for d in docs]


def save_sentiment_records(docs: list[dict], path: str) -> None:
    """Compute the chunk sentiments and save them as JSON.

    Args:
        docs (list[dict]): Chunks as returned by load_docs().
        path (str): Output JSON file.

    Returns:
        None
    """
    with open(path, "w", encoding="utf-8") as f:
        json.dump(build_sentiment_records(docs), f)

def load_sentiment_records() -> list[dict]:
    """Load the chunk sentiments saved.

    Returns:
        list[dict]: Records with id, company, industry, year and sentiment.
    """
    with open(SENTIMENT_FILE, encoding="utf-8") as f:
        return json.load(f)

def get_sentiment_label(polarity: float) -> str:
    """Name the sentiment of a polarity score.

    Args:
        polarity (float): Polarity score between -1.0 and 1.0.

    Returns:
        str: "Negative" if below 0, "Positive" if above 0, "Neutral" if exactly 0.
    """
    if polarity < 0:
        return "Negative"
    if polarity > 0:
        return "Positive"
    return "Neutral"

def plot_sentiment_for_results(results: list[dict], topic_records: list[dict],
                               sentiment_records: list[dict], group_by: str = "topic") -> Figure:
    """Plot the mean sentiment per year of the topics or industries found in a search.

    The results only choose which lines are drawn; each mean is computed over all the
    chunks of that topic or industry, so it does not depend on the few result chunks.

    Args:
        results (list[dict]): Chunks returned by the last search. If empty, all
            topics or industries are drawn.
        topic_records (list[dict]): Records from cluster.load_records().
        sentiment_records (list[dict]): Records from load_sentiment_records().
        group_by (str): "topic" or "industry"; one line is drawn per group.

    Returns:
        Figure: Matplotlib figure, ready for FigureCanvasTkAgg.
    """
    if group_by not in ("topic", "industry"):
        raise ValueError("group_by must be 'topic' or 'industry'")

    sentiments = pd.DataFrame(sentiment_records)[["id", "sentiment"]]
    df = pd.DataFrame(topic_records).merge(sentiments, on = "id", how = "inner")

    if results:
        result_ids = {r["id"] for r in results}
        groups = sorted(df.loc[df["id"].isin(result_ids), group_by].unique())
        if not groups:
            raise ValueError("none of the results are in the topic records; "
                             "regenerate topics.json if the corpus changed")
    else:
        groups = sorted(df[group_by].unique())

    subset = df[df[group_by].isin(groups)]
    summary = subset.groupby([group_by, "year"], as_index = False).agg(
            sentiment = ("sentiment", "mean"), chunks = ("id", "count"))
    industries = sorted(df["industry"].unique())

    figure = Figure(figsize = (8, 5.5))
    axes = figure.add_subplot()
    collections, tooltips = [], []
    for group in groups:
        label = f"Topic {group}" if group_by == "topic" else str(group).capitalize()
        if group_by == "topic":
            color =  matplotlib.colormaps["tab20"](int(group) % 20)
        else:
            color =  matplotlib.colormaps["tab10"](industries.index(group))
        points = summary[summary[group_by] == group].sort_values("year")

        axes.plot(points["year"], points["sentiment"], color = color, linewidth = 1.8, label = label)
        # Markers on top of the line; they are the points the tooltip reacts to
        collections.append(axes.scatter(points["year"], points["sentiment"], color = color,
                                        s = 50, zorder = 3))
        tooltips.append([f"{label} | {row.year}\nmean sentiment {row.sentiment:.3f}\n{row.chunks} chunks"
                         for row in points.itertuples()])

    axes.axhline(0, color = "gray", linestyle = ":", linewidth = 1)  # neutral reference
    axes.set_xticks(sorted(df["year"].unique()))
    axes.set_xlabel("Filing year")
    axes.set_ylabel("Mean polarity (-1 to 1)")
    title = f"Mean sentiment per {group_by} over time"
    axes.set_title(title + (" (topics found in the search results)" if results else ""))
    axes.legend(title = group_by.capitalize(), fontsize = 8, loc = "best")
    figure.tight_layout()

    attach_tooltip(figure, axes, collections, tooltips)
    return figure

if __name__ == "__main__":
    save_sentiment_records(load_docs(), SENTIMENT_FILE)
