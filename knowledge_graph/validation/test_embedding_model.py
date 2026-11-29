
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from knowledge_graph.semantic.embedding_model import DalilaEmbeddingModel

print("=== DALILA EMBEDDING MODEL TEST ===")

model = DalilaEmbeddingModel()

try:
    sentences = [
        "Je cherche un terrain industriel.",
        "Je veux acheter un lot pour construire une usine.",
        "What is the weather today?"
    ]

    vectors = model.encode(sentences)

    print("\nEmbedding results:")
    print("Number of sentences:", len(sentences))
    print("Vector shape:", vectors.shape)

    similarity = model.similarity(
        sentences[0],
        sentences[1]
    )

    print("\nSimilarity between related sentences:", similarity)

    if vectors.shape[1] > 0:
        print("\nSUCCESS: Multilingual embeddings work.")

except Exception as error:
    print("\nEMBEDDING TEST FAILED:")
    print(error)
