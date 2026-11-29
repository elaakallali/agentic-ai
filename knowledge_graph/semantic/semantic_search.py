
import json
from pathlib import Path
import sys

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from knowledge_graph.semantic.embedding_model import DalilaEmbeddingModel


INDEX_FILE = (
    ROOT / "knowledge_graph" / "data" /
    "generated" / "knowledge_embeddings.json"
)


class DalilaSemanticSearch:
    """Search AFI knowledge using semantic similarity."""

    def __init__(self):
        self.model = DalilaEmbeddingModel()
        self.index = self._load_index()

    def _load_index(self):
        if not INDEX_FILE.exists():
            raise FileNotFoundError(
                "Knowledge embedding index not found. "
                "Run knowledge_index.py first."
            )

        with open(INDEX_FILE, "r", encoding="utf-8") as file:
            return json.load(file)

    def search(self, question, top_k=3, threshold=0.35):

        if not isinstance(question, str) or not question.strip():
            return []

        if not 1 <= top_k <= 100:
            raise ValueError("top_k must be between 1 and 100.")

        if not -1 <= threshold <= 1:
            raise ValueError("Threshold must be between -1 and 1.")

        query_vector = self.model.encode(question)[0]

        results = []

        for entry in self.index:
            entry_vector = np.asarray(
                entry["embedding"],
                dtype=np.float32
            )

            similarity = float(query_vector @ entry_vector)

            if similarity >= threshold:
                results.append({
                    "id": entry["id"],
                    "question": entry["question"],
                    "answer": entry["answer"],
                    "language": entry["language"],
                    "similarity": similarity
                })

        results.sort(
            key=lambda item: item["similarity"],
            reverse=True
        )

        return results[:top_k]
