import json
import os

import numpy as np
from sklearn.cluster import AgglomerativeClustering
import umap

from src.utils.config import OUTPUT_DIR
from src.utils.corpus import load_docs
from src.utils.plotting import attach_tooltip

import textwrap
import pandas as pd

import matplotlib
from matplotlib.axes import Axes
from matplotlib.collections import PathCollection
from matplotlib.figure import Figure

TOPICS_FILE = os.path.join(OUTPUT_DIR, "topics.json")
NUM_TOPICS = 5 #


# ---- Load / save

def load_topic_records() -> list[dict]:
    """Load the topic records saved by run().

    Returns:
        list[dict]: Records read from the topics JSON file-
    """
    # the records written by run(); this is what plot_topics() takes
    with open(TOPICS_FILE, encoding="utf-8") as f:
        return json.load(f)


# ---- Clustering

def reduce(embeddings: np.ndarray, n: int = 2) -> tuple[umap.UMAP, np.ndarray]:
    """Reduce embeddings to fewer dimensions with UMAP.

    A fixed random_state makes UMAP single-threaded, which avoids the parallel
    code that crashes when run next to the UI and pyserini.

    Args:
        embeddings (np.ndarray): Embedding matrix with one row per chunk.
        n (int): Number of dimensions to keep.

    Returns:
        tuple[umap.UMAP, np.ndarray]: Fitted reducer and the
            reduced points.
    """
    embeddings = np.asarray(embeddings)
    reducer = umap.UMAP(
        n_components=min(n, embeddings.shape[1]),
        n_neighbors=min(15, len(embeddings) - 1),
        random_state=42,
    )
    return reducer, reducer.fit_transform(embeddings)


def fit(embeddings: np.ndarray, num_topics: int) -> tuple[umap.UMAP, np.ndarray, np.ndarray]:
    """Reduce embeddings to 2D and cluster them into topics.

    Args:
        embeddings (np.ndarray): Embedding matrix with one row per chunk.
        num_topics (int): Number of topics to find.

    Returns:
        tuple[umap.UMAP, np.ndarray, np.ndarray]: Fitted UMAP reducer, topic label
            for each chunk, and the centroid of each topic.
    """
    reducer, reduced = reduce(embeddings)
    labels = AgglomerativeClustering(n_clusters=num_topics).fit_predict(reduced)
    centroids = np.vstack(
        [reduced[labels == k].mean(axis=0) for k in range(num_topics)]
    )
    return reducer, labels, centroids


def transform(reducer: umap.UMAP, centroids: np.ndarray, embeddings: np.ndarray) -> np.ndarray:
    """Compute the topic distribution of each document from its distance to the topic centroids.z

    Args:
        reducer (umap.UMAP): Fitted reducer.
        centroids (np.ndarray): Topic centroids in the reduced space.
        embeddings (np.ndarray): Embedding matrix with one row per document.

    Returns:
        np.ndarray: Topic probabilities.
    """
    reduced = reducer.transform(np.asarray(embeddings))
    dists = np.linalg.norm(reduced[:, None, :] - centroids[None, :, :], axis=2)
    logits = -dists
    logits -= logits.max(axis=1, keepdims=True)  # numerical stability
    probs = np.exp(logits)
    topic_distributions = probs / probs.sum(axis=1, keepdims=True)
    return topic_distributions

def run(num_topics: int = NUM_TOPICS) -> None:
    """Cluster the corpus into topics and save the records used for plotting.

    Args:
        num_topics (int): Number of topics to find.

    Returns:
        None
    """
    docs = load_docs()
    embeddings = np.load(os.path.join(OUTPUT_DIR, "embeddings.npy"))

    reducer, labels, centroids = fit(embeddings, num_topics)
    confidence = transform(reducer, centroids, embeddings).max(axis=1)
    _, xy = reduce(embeddings, n=2)
    _, xyz = reduce(embeddings, n=3)

    records = [{
        "id": d["id"], "company": d["company"], "industry": d["industry"], "year": d["year"],
        "topic": int(labels[i]), "confidence": float(confidence[i]),
        "text": d["contents"][:300],
        "x": float(xy[i, 0]), "y": float(xy[i, 1]),
        "x3": float(xyz[i, 0]), "y3": float(xyz[i, 1]), "z3": float(xyz[i, 2]),
    } for i, d in enumerate(docs)]
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    with open(TOPICS_FILE, "w", encoding="utf-8") as f:
        json.dump(records, f)
    print(f"Wrote {len(records)} records -> {TOPICS_FILE}")

def build_tooltips(df: pd.DataFrame) -> list[str]:
    """Build the hover text of each chunk.

    Args:
        df (pd.DataFrame): Chunks with id, company, industry, year, topic and text.

    Returns:
        list[str]: One tooltip per row of df, in the same order.
    """
    return [f'{r["id"]}\n{r["company"]} | {r["industry"]} | {r["year"]} | topic {r["topic"]}\n'
            f'{textwrap.fill(r["text"][:200], width = 50)}' for r in df.to_dict("records")]


def draw_points(axes: Axes, df: pd.DataFrame, columns: list[str], color: str | tuple,
                label: str, highlighted: bool, zorder: int, alpha: float = 0.85) -> PathCollection:
    """Draw one group of chunks as a scatter collection.

    Args:
        axes (Axes): Axes (2D or 3D) to draw on.
        df (pd.DataFrame): Chunks to draw, with the coordinate columns and confidence.
        columns (list[str]): Coordinate columns.
        color (str | tuple): Color of the points.
        label (str): Legend label.
        highlighted (bool): If True, points are larger and have a black edge.
        zorder (int): Drawing order; higher values are drawn on top.
        alpha (float): Point opacity.

    Returns:
        PathCollection: The drawn points.
    """
    sizes = 12 + 60 * df["confidence"]
    if highlighted:
        sizes = sizes * 1.6
    extra_options = {"depthshade": False} if len(columns) == 3 else {}
    return axes.scatter(*[df[c] for c in columns], s = sizes, color = color, alpha = alpha,
                        edgecolors = "black" if highlighted else "none", linewidths = 0.6,
                        label = label, zorder = zorder, **extra_options)


def plot_topics(records: list[dict], dims: int = 2,
                highlight_ids: set[str] | None = None) -> Figure:
    """Plot the topic clusters as a scatter plot to embed in Tkinter.

    Args:
        records (list[dict]): Records from load_records().
        dims (int): 2 (with hover tooltips) or 3 (rotate with the mouse).
        highlight_ids (set[str] | None): Chunk ids to highlight. Only the topics that contain
            at least one of them are drawn; the other chunks of those topics appear as a faded
            gray backdrop. If None, every chunk is drawn and colored by topic.

    Returns:
        Figure: Matplotlib figure, ready for FigureCanvasTkAgg.
    """
    if dims not in (2, 3):
        raise ValueError("dims must be 2 or 3")

    df = pd.DataFrame(records)
    if highlight_ids is None:
        is_result = pd.Series(True, index = df.index)
    else:
        # Keep only the topics that contain at least one result
        topics_with_results = df.loc[df["id"].isin(highlight_ids), "topic"].unique()
        df = df[df["topic"].isin(topics_with_results)]
        is_result = df["id"].isin(highlight_ids)

    columns = ["x", "y"] if dims == 2 else ["x3", "y3", "z3"]
    figure = Figure(figsize = (8, 6))
    subplot_options = {"projection": "3d", "computed_zorder": False} if dims == 3 else {}
    axes = figure.add_subplot(**subplot_options)
    cmap = matplotlib.colormaps["tab20"]

    collections, tooltips = [], []
    backdrop = df[~is_result]
    if not backdrop.empty:
        collections.append(draw_points(axes, backdrop, columns, "lightgray", "Other chunks",
                                       highlighted = False, zorder = 1, alpha = 0.35))
        tooltips.append(build_tooltips(backdrop) if dims == 2 else [])
    for topic, group in df[is_result].groupby("topic"):
        collections.append(draw_points(axes, group, columns, cmap(int(topic) % 20),
                                       f"Topic {topic}", highlighted = highlight_ids is not None,
                                       zorder = 2))
        tooltips.append(build_tooltips(group) if dims == 2 else [])

    axes.set_xlabel("UMAP 1")
    axes.set_ylabel("UMAP 2")
    axes.set_xticks([])
    axes.set_yticks([])
    if dims == 3:
        axes.set_zlabel("UMAP 3")
        axes.set_zticks([])
    axes.set_title("Topics of the search results" if highlight_ids is not None else "Topic map")
    axes.legend(title = "Topic", fontsize = 8, loc = "best")
    figure.tight_layout()

    # Hover tooltips
    if dims == 2:
        attach_tooltip(figure, axes, collections, tooltips)
    return figure


def plot_topics_for_results(results: list[dict], records: list[dict], dims: int = 2) -> Figure:
    """Plot the topic map highlighting the chunks of the last search.

    Args:
        results (list[dict]): Chunks returned by the last search.
        records (list[dict]): Records from the topics.
        dims (int): 2 or 3 dimensions.

    Returns:
        Figure: Topic scatter plot.
    """
    highlight_ids = {r["id"] for r in results} or None
    return plot_topics(records, dims = dims, highlight_ids = highlight_ids)

if __name__ == "__main__":
    run()
