from sentence_transformers import SentenceTransformer


class EmbeddingModel:
    def __init__(self, model_name="sentence-transformers/all-MiniLM-L6-v2"):
        self.model = SentenceTransformer(model_name)

    def encode(self, texts):
        return self.model.encode(
            texts,
            convert_to_numpy=True,
            normalize_embeddings=True
        )


if __name__ == "__main__":
    model = EmbeddingModel()

    sample_texts = [
        "Artificial Intelligence can process natural language.",
        "TruthLens verifies factual claims using evidence."
    ]

    embeddings = model.encode(sample_texts)

    print("Embedding shape:", embeddings.shape)
    print("Model loaded successfully!")
