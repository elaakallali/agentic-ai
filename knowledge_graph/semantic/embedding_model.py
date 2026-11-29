
import os


class DalilaEmbeddingModel:
    """Multilingual sentence embedding model for Dalila."""

    def __init__(self, model_name=None):
        from sentence_transformers import SentenceTransformer

        self.model_name = model_name or os.getenv(
            "SEMANTIC_MODEL_NAME",
            "paraphrase-multilingual-MiniLM-L12-v2",
        )

        print("Loading Dalila multilingual embedding model...")

        self.model = SentenceTransformer(self.model_name)

        print("Embedding model loaded successfully.")

    def encode(self, texts):
        """Convert one or multiple texts into numerical vectors."""

        if isinstance(texts, str):
            texts = [texts]

        if not texts:
            return []

        return self.model.encode(
            texts,
            convert_to_numpy=True,
            normalize_embeddings=True
        )

    def similarity(self, first_text, second_text):
        """Calculate cosine similarity between two texts."""

        first_vector = self.encode(first_text)[0]
        second_vector = self.encode(second_text)[0]

        return float(first_vector @ second_vector)
