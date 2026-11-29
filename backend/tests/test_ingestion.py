import json

import pytest

from app.rag.ingestion import _chunks, ingest_config, ingest_source


def test_text_source_is_chunked_with_traceable_metadata(tmp_path) -> None:
    source_file = tmp_path / "procedure.txt"
    source_file.write_text("Première étape. Deuxième étape.", encoding="utf-8")

    records = ingest_source(
        {
            "id": "afi-procedure",
            "title": "Procédure AFI",
            "path": str(source_file),
            "reference": "Guide AFI validé",
            "date": "2026-11-28",
            "tags": ["procédure"],
        }
    )

    assert records[0]["id"] == "afi-procedure-0001"
    assert records[0]["reference"] == "Guide AFI validé"
    assert records[0]["date"] == "2026-11-28"
    assert "Première étape" in records[0]["content"]


def test_config_ignores_disabled_sources_and_writes_json(tmp_path) -> None:
    source_file = tmp_path / "approved.txt"
    source_file.write_text("Information AFI approuvée.", encoding="utf-8")
    config_file = tmp_path / "sources.json"
    config_file.write_text(
        json.dumps(
            {
                "sources": [
                    {"id": "approved", "title": "AFI", "path": str(source_file)},
                    {"id": "disabled", "title": "Non validée", "path": "missing.txt", "enabled": False},
                ]
            }
        ),
        encoding="utf-8",
    )
    output_file = tmp_path / "corpus.json"

    count = ingest_config(config_file, output_file)

    assert count == 1
    assert json.loads(output_file.read_text(encoding="utf-8"))[0]["id"] == "approved-0001"


def test_source_requires_exactly_one_location() -> None:
    with pytest.raises(ValueError, match="exactly one"):
        ingest_source({"id": "bad", "title": "Bad"})


def test_chunking_preserves_all_sentences() -> None:
    chunks = _chunks("Un. Deux. Trois.", size=8)

    assert " ".join(chunks) == "Un. Deux. Trois."
