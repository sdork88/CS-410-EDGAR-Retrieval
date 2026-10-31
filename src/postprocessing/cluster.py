from typing import List
from sklearn.cluster import AgglomerativeClustering

class TopicModel:
    def __init__(self, num_topics: int):
        self.num_topics = num_topics

    def fit(self, texts, embeddings):
        # TODO
        return self

    def transform(self, texts, embeddings):
        # TODO
        return topic_distributions
    def plot_topics(self):
        # TODO
        return None