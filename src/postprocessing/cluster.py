import json
import os

import numpy as np
from sklearn.cluster import AgglomerativeClustering
import umap

from src.utils.config import OUTPUT_DIR
from src.utils.corpus import load_docs

import pandas as pd
import plotly.express as px

TOPICS_FILE = os.path.join(OUTPUT_DIR, "topics.json")
NUM_TOPICS = 5 #


# ---- Load / save

def load_records():
    # the records written by run(); this is what plot_topics() takes
    with open(TOPICS_FILE, encoding="utf-8") as f:
        return json.load(f)


# ---- Clustering

def reduce(embeddings, n=2):
    # UMAP down to n dimensions. random_state makes it single-threaded, which avoids
    # the parallel code that crashes when run next to the UI and pyserini.
    # Returns the fitted reducer (for transform) and the reduced points.
    embeddings = np.asarray(embeddings)
    reducer = umap.UMAP(
        n_components=min(n, embeddings.shape[1]),
        n_neighbors=min(15, len(embeddings) - 1),
        random_state=42,
    )
    return reducer, reducer.fit_transform(embeddings)


def fit(embeddings, num_topics):
    # reduces to 2D and clusters. Returns reducer, labels (topic per chunk) and centroids.
    reducer, reduced = reduce(embeddings)
    labels = AgglomerativeClustering(n_clusters=num_topics).fit_predict(reduced)
    centroids = np.vstack(
        [reduced[labels == k].mean(axis=0) for k in range(num_topics)]
    )
    return reducer, labels, centroids


def transform(reducer, centroids, embeddings):
    # (n_docs, num_topics) topic probabilities; closer to a centroid = higher
    reduced = reducer.transform(np.asarray(embeddings))
    dists = np.linalg.norm(reduced[:, None, :] - centroids[None, :, :], axis=2)
    logits = -dists
    logits -= logits.max(axis=1, keepdims=True)  # numerical stability
    probs = np.exp(logits)
    topic_distributions = probs / probs.sum(axis=1, keepdims=True)
    return topic_distributions

def run(num_topics=NUM_TOPICS):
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


# plotting (TODO) you can also call this in main or place above run i put it at the bottom since it is incomplete.

def plot_topics(records=None, dims=2):
    # dims=2 -> plot x, y.  dims=3 -> plot x3, y3, z3.
    # Ideas: color by topic or year, hover shows company / year / text, filter by industry / year.
    # Return the figure for the UI to embed.
    if dims not in (2, 3):
        raise ValueError("dims must be 2 or 3")
    if records is None:
        records = load_records()
    if not records:
        raise ValueError("no records; run `python -m src.postprocessing.cluster` first")
    
    df = pd.DataFrame(records)
    # plot 2d
    cluster_plot_2d = px.scatter(
        df,
        x="x",
        y="y",
        color = "topic",
        size = "confidence",
        hover_name = "id",
        hover_data = ["company", "industry", "year", "topic", "text"],
        symbol = "topic",
        #height = 500,
        #width = 700
    )

    cluster_plot_2d.show()
    cluster_plot_2d.write_html("cluster_plot_2d.html", auto_open=True)

    # plot 3d
    cluster_plot_3d = px.scatter_3d(
        df,
        x="x3",
        y="y3",
        z="z3",
        color = "topic",
        size = "confidence",
        hover_name = "id",
        hover_data = ["company", "industry", "year", "topic", "text"],
        symbol = "topic",
        #height = 500,
        #width = 700
    )

    cluster_plot_3d.show()
    cluster_plot_3d.write_html("cluster_plot_3d.html", auto_open=True)

    
    # TODO: build the interactive figure from coords, topics, years, industries and hover
    # can save a plotly plot to html for intereactive or find another static method just an idea.
    raise NotImplementedError


if __name__ == "__main__":
    run()
