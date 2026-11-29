import json

import pytest

from app.agent.learning import (
    export_approved,
    proposal_states,
    propose_learning,
    record_gap_safely,
    review_learning,
)


def test_proposal_anonymizes_personal_data(tmp_path) -> None:
    journal = tmp_path / "journal.jsonl"

    proposal_id = propose_learning(
        "Mon CIN est 12345678, expliquez cette aide",
        "fr",
        "no_relevant_source",
        journal,
    )

    state = proposal_states(journal)[proposal_id]
    assert state["status"] == "pending"
    assert "12345678" not in state["question"]
    assert "[CIN]" in state["question"]


def test_approval_and_rollback_are_append_only(tmp_path) -> None:
    journal = tmp_path / "journal.jsonl"
    proposal_id = propose_learning(
        "Question AFI", "fr", "manual", journal, "Réponse validable"
    )

    review_learning(proposal_id, "approved", "expert-afi", journal, "Vérifié")
    assert proposal_states(journal)[proposal_id]["status"] == "approved"
    review_learning(proposal_id, "rolled_back", "expert-afi", journal, "Obsolète")

    lines = journal.read_text(encoding="utf-8").splitlines()
    assert len(lines) == 3
    assert proposal_states(journal)[proposal_id]["status"] == "rolled_back"


def test_only_pending_proposal_can_be_approved(tmp_path) -> None:
    journal = tmp_path / "journal.jsonl"
    proposal_id = propose_learning("Question", "fr", "manual", journal)
    review_learning(proposal_id, "rejected", "reviewer", journal)

    with pytest.raises(ValueError, match="pending"):
        review_learning(proposal_id, "approved", "reviewer", journal)


def test_approval_requires_and_accepts_human_validated_answer(tmp_path) -> None:
    journal = tmp_path / "journal.jsonl"
    proposal_id = propose_learning("Question détectée", "fr", "gap", journal)

    with pytest.raises(ValueError, match="validated answer"):
        review_learning(proposal_id, "approved", "expert-afi", journal)

    review_learning(
        proposal_id,
        "approved",
        "expert-afi",
        journal,
        answer="Réponse officielle AFI",
    )
    assert proposal_states(journal)[proposal_id]["suggested_answer"] == (
        "Réponse officielle AFI"
    )


def test_export_contains_only_approved_answered_proposals(tmp_path) -> None:
    journal = tmp_path / "journal.jsonl"
    approved = propose_learning("Question validée", "fr", "manual", journal, "Réponse officielle")
    rejected = propose_learning("Question rejetée", "fr", "manual", journal, "Mauvaise réponse")
    propose_learning("Sans réponse", "fr", "manual", journal)
    review_learning(approved, "approved", "expert-afi", journal)
    review_learning(rejected, "rejected", "expert-afi", journal)
    output = tmp_path / "approved.json"

    count = export_approved(journal, output)
    records = json.loads(output.read_text(encoding="utf-8"))

    assert count == 1
    assert records[0]["content"] == "Réponse officielle"
    assert "expert-afi" in records[0]["reference"]


def test_disabled_or_broken_journal_never_blocks_chat(tmp_path) -> None:
    assert record_gap_safely("Question", "fr", None) is None
    directory_instead_of_file = tmp_path / "journal"
    directory_instead_of_file.mkdir()
    assert record_gap_safely("Question", "fr", directory_instead_of_file) is None
