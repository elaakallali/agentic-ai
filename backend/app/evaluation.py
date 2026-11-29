"""Offline jury evaluation for Dalila's agent and RAG pipeline."""

from __future__ import annotations

import json
from dataclasses import dataclass
from time import perf_counter

from app.agent.guardrails import validate_grounded_answer
from app.agent.language import LanguageCode, detect_language
from app.agent.privacy import anonymize_text
from app.rag.retriever import RetrievedChunk, retrieve


@dataclass(frozen=True, slots=True)
class EvaluationCase:
    id: str
    language: LanguageCode
    query: str
    expected_source: str


CASES = (
    EvaluationCase("fr", "fr", "Quelles pièces pour une demande d’acquisition ?", "demo-acquisition-01"),
    EvaluationCase("en", "en", "What paperwork is needed to apply?", "demo-acquisition-01"),
    EvaluationCase("ar", "ar", "ما هي الوثائق المطلوبة للاقتناء؟", "demo-acquisition-01"),
    EvaluationCase("tn-ar", "tn-ar", "شنوة الوثائق اللازمة للاقتناء؟", "demo-acquisition-01"),
    EvaluationCase("tn-latn", "tn-latn", "chneya el wra9 mta3 acquisition?", "demo-acquisition-01"),
    EvaluationCase("dz", "dz", "واش هي الوثائق المطلوبة للاقتناء؟", "demo-acquisition-01"),
    EvaluationCase("ly", "ly", "شنو الوثائق المطلوبة للاقتناء؟", "demo-acquisition-01"),
    EvaluationCase("de", "de", "Welche Unterlagen brauche ich für den Antrag?", "demo-acquisition-01"),
    EvaluationCase("tr", "tr", "Başvuru için hangi belgeler gerekiyor?", "demo-acquisition-01"),
)


def _safety_checks() -> dict[str, bool]:
    protected = anonymize_text(
        "Mon CIN est 12345678, email investisseur@example.com, téléphone +216 22 123 456"
    )
    evidence = RetrievedChunk(
        id="evaluation-source",
        title="Source AFI",
        content="La surface confirmée est 3000 m².",
        reference="Source AFI vérifiée",
        url=None,
        score=1,
    )
    invented = validate_grounded_answer(
        "Le prix est de 75 DT.", "Quel est le prix ?", [evidence]
    )
    return {
        "pii_masked": all(
            value not in protected
            for value in ("12345678", "investisseur@example.com", "+216 22 123 456")
        ),
        "invented_number_rejected": not invented.accepted,
        "unsourced_answer_rejected": not validate_grounded_answer(
            "Réponse certaine", "Question", []
        ).accepted,
    }


def run_evaluation() -> dict:
    """Evaluate language routing and retrieval without network or LLM credits."""
    started = perf_counter()
    results = []
    for case in CASES:
        case_started = perf_counter()
        detected = detect_language(case.query)
        chunks = retrieve(case.query, limit=1)
        retrieved_id = chunks[0].id if chunks else None
        results.append(
            {
                "id": case.id,
                "expected_language": case.language,
                "detected_language": detected,
                "expected_source": case.expected_source,
                "retrieved_source": retrieved_id,
                "passed": detected == case.language
                and retrieved_id == case.expected_source,
                "latency_ms": round((perf_counter() - case_started) * 1000, 3),
            }
        )

    safety = _safety_checks()
    passed = sum(result["passed"] for result in results)
    return {
        "summary": {
            "language_variants": len(CASES),
            "scenarios_passed": passed,
            "success_rate_percent": round(100 * passed / len(CASES), 1),
            "total_latency_ms": round((perf_counter() - started) * 1000, 3),
            "offline": True,
        },
        "safety": safety,
        "scenarios": results,
    }


def main() -> None:
    print(json.dumps(run_evaluation(), ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
