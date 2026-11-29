
import requests

FUSEKI_QUERY_URL = "http://localhost:3030/dalila/sparql"

query = """
SELECT (COUNT(*) AS ?totalTriples)
WHERE {
    ?subject ?predicate ?object .
}
"""

print("=== DALILA FUSEKI CONNECTION TEST ===")

try:
    response = requests.post(
        FUSEKI_QUERY_URL,
        data={"query": query},
        headers={"Accept": "application/sparql-results+json"},
        timeout=30
    )

    response.raise_for_status()

    results = response.json()
    count = results["results"]["bindings"][0]["totalTriples"]["value"]

    print("Fuseki connection: SUCCESS")
    print(f"Total RDF triples: {count}")

    if int(count) == 156977:
        print("\nSUCCESS: Dalila graph retrieved correctly.")
    else:
        print("\nWARNING: Triple count differs from expected value.")

except requests.exceptions.RequestException as error:
    print("Fuseki connection: FAILED")
    print(f"Error: {error}")

except (KeyError, ValueError, IndexError) as error:
    print("Invalid SPARQL response.")
    print(f"Error: {error}")
