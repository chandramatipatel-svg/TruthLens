from pathlib import Path

import faiss
import numpy as np


class FAISSIndex:
    def __init__(self, dimension=384):
        self.dimension = dimension
        self.index = faiss.IndexFlatIP(dimension)

    def add_embeddings(self, embeddings):
        vectors = np.asarray(embeddings, dtype=np.float32)

        if vectors.ndim != 2 or vectors.shape[1] != self.dimension:
            raise ValueError("Embedding dimensions do not match the index.")

        if not np.isfinite(vectors).all():
            raise ValueError("Embeddings contain invalid values.")

        self.index.add(vectors)

    def search(self, query_embedding, top_k=5):
        if self.index.ntotal == 0:
            return [], []

        if top_k <= 0:
            raise ValueError("top_k must be greater than zero.")

        query = np.asarray(query_embedding, dtype=np.float32).reshape(1, -1)

        if query.shape[1] != self.dimension:
            raise ValueError("Query embedding dimension does not match.")

        if not np.isfinite(query).all():
            raise ValueError("Query embedding contains invalid values.")

        scores, indices = self.index.search(
            query,
            min(top_k, self.index.ntotal)
        )

        return indices[0].tolist(), scores[0].tolist()

    def save(self, file_path):
        path = Path(file_path)
        path.parent.mkdir(parents=True, exist_ok=True)
        faiss.write_index(self.index, str(path))

    def load(self, file_path):
        self.index = faiss.read_index(str(file_path))
        self.dimension = self.index.d
