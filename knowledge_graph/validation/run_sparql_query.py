
from pathlib import Path
import sys
from rdflib import Graph

ROOT = Path(__file__).resolve().parents[2]

GRAPH_FILE = (
    ROOT / "knowledge_graph" / "data" /
    "generated" / "afi-knowledge-graph.ttl"
)

QUERY_DIR = ROOT / "knowledge_graph" / "queries"

if len(sys.argv) < 2:
    print("Usage: python run_sparql_query.py <query_file>")
    sys.exit(1)

query_file = QUERY_DIR / sys.argv[1]

if not GRAPH_FILE.exists():
    raise FileNotFoundError(GRAPH_FILE)

if not query_file.exists():
    raise FileNotFoundError(query_file)

print("=== DALILA SPARQL QUERY TEST ===")

graph = Graph()
graph.parse(GRAPH_FILE, format="turtle")

print(f"Knowledge graph loaded: {len(graph)} triples")
print(f"Query: {query_file.name}")

query = query_file.read_text(encoding="utf-8")
results = graph.query(query)

print("\n=== QUERY RESULTS ===")

count = 0

for count, row in enumerate(results, start=1):
    print(f"\nResult {count}:")
    for variable, value in row.asdict().items():
        print(f"{variable}: {value}")

print(f"\nTotal results returned: {count}")
print("\n=== SPARQL TEST COMPLETED ===")
