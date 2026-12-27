import json
from pathlib import Path

from app.database.connection import SessionLocal
from app.models.document_chunk import DocumentChunk
from ml_pipeline.embeddings.embedding_model import EmbeddingModel
from ml_pipeline.retrieval.faiss_index import FAISSIndex


PROJECT_ROOT = Path(__file__).resolve().parents[2]
INDEX_DIR = PROJECT_ROOT / "storage" / "vector_indexes"
INDEX_PATH = INDEX_DIR / "truthlens.index"
METADATA_PATH = INDEX_DIR / "truthlens_metadata.json"


class DocumentRetriever:
    def __init__(self):
        self.embedding_model = None
        self.faiss_index = FAISSIndex(dimension=384)
        self.chunks = []

    def _get_embedding_model(self):
        if self.embedding_model is None:
            self.embedding_model = EmbeddingModel()
        return self.embedding_model

    def build_index(self):
        db = SessionLocal()

        try:
            self.chunks = (
                db.query(DocumentChunk)
                .order_by(DocumentChunk.id)
                .all()
            )

            if not self.chunks:
                return 0

            texts = [chunk.content for chunk in self.chunks]
            embeddings = self._get_embedding_model().encode(texts)

            self.faiss_index = FAISSIndex(dimension=384)
            self.faiss_index.add_embeddings(embeddings)

            return len(self.chunks)

        finally:
            db.close()

    def save_index(self):
        INDEX_DIR.mkdir(parents=True, exist_ok=True)
        self.faiss_index.save(INDEX_PATH)

        metadata = [
            {
                "chunk_id": chunk.id,
                "document_id": chunk.document_id,
                "page_number": chunk.page_number,
                "content": chunk.content
            }
            for chunk in self.chunks
        ]

        with open(METADATA_PATH, "w", encoding="utf-8") as file:
            json.dump(metadata, file, ensure_ascii=False, indent=4)

    def load_index(self):
        if not INDEX_PATH.exists() or not METADATA_PATH.exists():
            return False

        self.faiss_index.load(INDEX_PATH)

        with open(METADATA_PATH, "r", encoding="utf-8") as file:
            metadata = json.load(file)

        if len(metadata) != self.faiss_index.index.ntotal:
            raise ValueError("FAISS index and metadata do not match.")

        self.chunks = metadata
        return True

    def search(self, query, top_k=5):
        if not self.chunks:
            return []

        query_embedding = self._get_embedding_model().encode([query])

        indices, scores = self.faiss_index.search(
            query_embedding,
            top_k=top_k
        )

        results = []

        for index, score in zip(indices, scores):
            if index < 0 or index >= len(self.chunks):
                continue

            chunk = self.chunks[index]

            if isinstance(chunk, dict):
                item = chunk.copy()
            else:
                item = {
                    "chunk_id": chunk.id,
                    "document_id": chunk.document_id,
                    "page_number": chunk.page_number,
                    "content": chunk.content
                }

            item["similarity_score"] = float(score)
            results.append(item)

        return results


if __name__ == "__main__":
    retriever = DocumentRetriever()
    total = retriever.build_index()
    retriever.save_index()

    print(f"Indexed document chunks: {total}")
    print(f"FAISS index saved: {INDEX_PATH}")

    results = retriever.search(
        "How does TruthLens verify factual information?"
    )

    for result in results:
        print(result)
