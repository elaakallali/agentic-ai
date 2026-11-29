
import os

import requests


class FusekiClient:
    """HTTP client for querying an Apache Jena Fuseki dataset."""

    def __init__(
        self,
        base_url=None,
        dataset=None,
        timeout=None,
    ):
        base_url = base_url or os.getenv(
            "FUSEKI_BASE_URL", "http://127.0.0.1:3030"
        )
        dataset = dataset or os.getenv("FUSEKI_DATASET", "dalila")
        timeout = timeout or float(os.getenv("FUSEKI_TIMEOUT_SECONDS", "10"))
        base_url = base_url.rstrip("/")
        self.query_url = f"{base_url}/{dataset}/sparql"
        self.update_url = f"{base_url}/{dataset}/update"
        self.timeout = timeout

        self.session = requests.Session()

    def select(self, query):
        """Execute a SPARQL SELECT query and return its bindings."""

        response = self.session.post(
            self.query_url,
            data={"query": query},
            headers={
                "Accept": "application/sparql-results+json"
            },
            timeout=self.timeout
        )

        response.raise_for_status()

        data = response.json()
        return data["results"]["bindings"]

    def ask(self, query):
        """Execute a SPARQL ASK query and return True or False."""

        response = self.session.post(
            self.query_url,
            data={"query": query},
            headers={
                "Accept": "application/sparql-results+json"
            },
            timeout=self.timeout
        )

        response.raise_for_status()

        return response.json()["boolean"]

    def update(self, query):
        """Execute a SPARQL UPDATE query."""

        response = self.session.post(
            self.update_url,
            data={"update": query},
            timeout=self.timeout
        )

        response.raise_for_status()

        return True

    def close(self):
        """Close the HTTP session."""

        self.session.close()
