
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from knowledge_graph.retrieval.knowledge_retriever import KnowledgeRetriever
from knowledge_graph.semantic.embedding_model import DalilaEmbeddingModel


INDEX_DIR = ROOT / "knowledge_graph" / "data" / "generated"
INDEX_FILE = INDEX_DIR / "knowledge_embeddings.json"


class KnowledgeEmbeddingIndex:

    def __init__(self):
        self.model = DalilaEmbeddingModel()
        self.retriever = KnowledgeRetriever()

    def build_index(self):
        print("\nRetrieving AFI knowledge entries...")

        entries = self.retriever.search_knowledge(limit=100)

        if not entries:
            raise RuntimeError("No knowledge entries found.")

        print(f"Entries retrieved: {len(entries)}")

        texts = []

        for entry in entries:
            question = entry.get("question") or ""
            keywords = entry.get("keywords") or ""
            answer = entry.get("answer") or ""

            texts.append(
                f"Question: {question}\n"
                f"Keywords: {keywords}"

            )

        print("\nGenerating embeddings...")

        embeddings = self.model.encode(texts)

        index = []

        for entry, embedding in zip(entries, embeddings):
            index.append({
                "id": entry["id"],
                "question": entry["question"],
                "answer": entry["answer"],
                "language": entry["language"],
                "keywords": entry["keywords"],
                "embedding": embedding.tolist()
            })

        INDEX_DIR.mkdir(parents=True, exist_ok=True)

        with open(INDEX_FILE, "w", encoding="utf-8") as file:
            json.dump(index, file, ensure_ascii=False)

        print("\n=== KNOWLEDGE INDEX SUMMARY ===")
        print(f"Entries indexed: {len(index)}")
        print(f"Embedding dimensions: {embeddings.shape[1]}")
        print(f"Index file: {INDEX_FILE}")

        return index

    def close(self):
        self.retriever.close()


if __name__ == "__main__":
    index_builder = KnowledgeEmbeddingIndex()

    try:
        index_builder.build_index()
        print("\nSUCCESS: Knowledge embedding index created.")

    except Exception as error:
        print("\nINDEX GENERATION FAILED:")
        print(error)

    finally:
        index_builder.close()
