"""Controlled learning proposals with an append-only audit journal."""

from __future__ import annotations

import argparse
import json
import threading
import uuid
from datetime import datetime, timezone
from pathlib import Path
from typing import Literal

from app.agent.privacy import anonymize_text

ReviewAction = Literal["approved", "rejected", "rolled_back"]
_JOURNAL_LOCK = threading.Lock()


def _timestamp() -> str:
    return datetime.now(timezone.utc).isoformat()


def _append_event(journal_path: str | Path, event: dict) -> None:
    path = Path(journal_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    serialized = json.dumps(event, ensure_ascii=False, separators=(",", ":"))
    with _JOURNAL_LOCK, path.open("a", encoding="utf-8") as journal:
        journal.write(serialized + "\n")
        journal.flush()


def propose_learning(
    question: str,
    language: str,
    reason: str,
    journal_path: str | Path,
    suggested_answer: str | None = None,
) -> str:
    """Create a sanitized proposal that requires human approval."""
    proposal_id = str(uuid.uuid4())
    _append_event(
        journal_path,
        {
            "event": "proposed",
            "proposal_id": proposal_id,
            "timestamp": _timestamp(),
            "question": anonymize_text(question),
            "language": language,
            "reason": reason,
            "suggested_answer": anonymize_text(suggested_answer)
            if suggested_answer
            else None,
            "status": "pending",
        },
    )
    return proposal_id


def read_journal(journal_path: str | Path) -> list[dict]:
    path = Path(journal_path)
    if not path.exists():
        return []
    events: list[dict] = []
    for line_number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        if not line.strip():
            continue
        try:
            events.append(json.loads(line))
        except json.JSONDecodeError as exc:
            raise ValueError(f"Invalid learning journal line {line_number}") from exc
    return events


def proposal_states(journal_path: str | Path) -> dict[str, dict]:
    """Replay immutable events to obtain the current state of each proposal."""
    states: dict[str, dict] = {}
    for event in read_journal(journal_path):
        proposal_id = event["proposal_id"]
        if event["event"] == "proposed":
            states[proposal_id] = dict(event)
        elif proposal_id in states:
            states[proposal_id]["status"] = event["status"]
            if event.get("suggested_answer"):
                states[proposal_id]["suggested_answer"] = event["suggested_answer"]
            states[proposal_id]["reviewer"] = event.get("reviewer")
            states[proposal_id]["review_note"] = event.get("note")
            states[proposal_id]["reviewed_at"] = event["timestamp"]
    return states


def review_learning(
    proposal_id: str,
    action: ReviewAction,
    reviewer: str,
    journal_path: str | Path,
    note: str = "",
    answer: str | None = None,
) -> None:
    """Append a human review decision without rewriting history."""
    states = proposal_states(journal_path)
    if proposal_id not in states:
        raise KeyError(f"Unknown proposal: {proposal_id}")
    current_status = states[proposal_id]["status"]
    if action == "rolled_back" and current_status != "approved":
        raise ValueError("Only an approved proposal can be rolled back")
    if action in {"approved", "rejected"} and current_status != "pending":
        raise ValueError("Only a pending proposal can be reviewed")
    if action == "approved" and not (answer or states[proposal_id].get("suggested_answer")):
        raise ValueError("An approved proposal requires a validated answer")
    _append_event(
        journal_path,
        {
            "event": "reviewed",
            "proposal_id": proposal_id,
            "timestamp": _timestamp(),
            "status": action,
            "reviewer": reviewer,
            "note": note,
            "suggested_answer": anonymize_text(answer) if answer else None,
        },
    )


def export_approved(journal_path: str | Path, output_path: str | Path) -> int:
    """Export approved proposals with answers as retrievable RAG chunks."""
    records = []
    for proposal_id, state in proposal_states(journal_path).items():
        if state["status"] != "approved" or not state.get("suggested_answer"):
            continue
        records.append(
            {
                "id": f"learning-{proposal_id}",
                "title": state["question"],
                "content": state["suggested_answer"],
                "reference": (
                    f"Apprentissage validé par {state.get('reviewer', 'responsable')}"
                ),
                "url": None,
                "tags": ["validated-learning", state["language"]],
            }
        )
    destination = Path(output_path)
    destination.parent.mkdir(parents=True, exist_ok=True)
    destination.write_text(
        json.dumps(records, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    return len(records)


def record_gap_safely(
    question: str,
    language: str,
    journal_path: str | Path | None,
) -> str | None:
    """Record a retrieval gap without ever breaking the chat request."""
    if not journal_path:
        return None
    try:
        return propose_learning(
            question, language, "no_relevant_source", journal_path
        )
    except (OSError, ValueError):
        return None


def main() -> None:
    parser = argparse.ArgumentParser(description="Review Dalila learning proposals")
    parser.add_argument("--journal", required=True)
    subparsers = parser.add_subparsers(dest="command", required=True)
    subparsers.add_parser("list")
    review = subparsers.add_parser("review")
    review.add_argument("proposal_id")
    review.add_argument("action", choices=["approved", "rejected", "rolled_back"])
    review.add_argument("--reviewer", required=True)
    review.add_argument("--note", default="")
    review.add_argument("--answer")
    export = subparsers.add_parser("export")
    export.add_argument("--output", required=True)
    args = parser.parse_args()

    if args.command == "list":
        print(json.dumps(proposal_states(args.journal), ensure_ascii=False, indent=2))
    elif args.command == "review":
        review_learning(
            args.proposal_id,
            args.action,
            args.reviewer,
            args.journal,
            args.note,
            args.answer,
        )
    else:
        count = export_approved(args.journal, args.output)
        print(f"Exported {count} approved learning chunks")


if __name__ == "__main__":
    main()
