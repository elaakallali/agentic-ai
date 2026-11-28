import app.agent.llm as llm_module
from app.agent.llm import LLMConfig, build_messages, generate_answer
from app.agent.orchestrator import analyze_message
from app.rag.retriever import retrieve


def _configured() -> LLMConfig:
    return LLMConfig(
        provider="huggingface",
        api_key="test-token",
        model="test/model",
        base_url="https://example.test/v1/chat/completions",
        timeout_seconds=1,
    )


def test_prompt_contains_language_analysis_and_rag_context() -> None:
    question = "Quelles pièces faut-il pour l’acquisition ?"
    analysis = analyze_message(question)
    chunks = retrieve(question)

    messages = build_messages(question, analysis, chunks)

    assert "français" in messages[0]["content"]
    assert "get_procedure" in messages[0]["content"]
    assert "N’invente jamais" in messages[0]["content"]
    assert chunks[0].reference in messages[1]["content"]
    assert question in messages[1]["content"]


def test_generate_answer_parses_hugging_face_response(monkeypatch) -> None:
    captured = {}

    def fake_post(url, payload, api_key, timeout):
        captured.update(url=url, payload=payload, api_key=api_key, timeout=timeout)
        return {"choices": [{"message": {"content": "  Réponse sourcée.  "}}]}

    monkeypatch.setattr(llm_module, "_post_json", fake_post)
    question = "Quels services propose l’AFI ?"
    result = generate_answer(
        question,
        analyze_message(question),
        retrieve(question),
        _configured(),
    )

    assert result.succeeded is True
    assert result.message == "Réponse sourcée."
    assert captured["api_key"] == "test-token"
    assert captured["payload"]["model"] == "test/model"


def test_generate_answer_parses_ollama_response_without_token(monkeypatch) -> None:
    captured = {}

    def fake_post(url, payload, api_key, timeout):
        captured.update(url=url, payload=payload, api_key=api_key, timeout=timeout)
        return {
            "message": {
                "role": "assistant",
                "content": "Réponse locale sourcée.",
                "thinking": "Ce raisonnement ne doit pas être affiché.",
            }
        }

    monkeypatch.setattr(llm_module, "_post_json", fake_post)
    question = "Quels services propose l’AFI ?"
    result = generate_answer(
        question,
        analyze_message(question),
        retrieve(question),
        LLMConfig(
            provider="ollama",
            model="dalila-qwen",
            base_url="http://127.0.0.1:11434/api/chat",
            timeout_seconds=60,
            num_ctx=1024,
            num_predict=512,
            num_gpu=0,
        ),
    )

    assert result.succeeded is True
    assert result.message == "Réponse locale sourcée."
    assert captured["api_key"] == ""
    assert captured["payload"]["stream"] is False
    assert captured["payload"]["options"] == {
        "temperature": 0.2,
        "num_ctx": 1024,
        "num_predict": 512,
        "num_gpu": 0,
    }


def test_generate_answer_never_sends_personal_data(monkeypatch) -> None:
    captured = {}

    def fake_post(url, payload, api_key, timeout):
        captured["payload"] = payload
        return {"choices": [{"message": {"content": "Réponse protégée"}}]}

    monkeypatch.setattr(llm_module, "_post_json", fake_post)
    question = "Mon CIN est 12345678 et mon email est user@example.com. Je cherche un terrain."
    result = generate_answer(
        question,
        analyze_message(question),
        retrieve(question),
        _configured(),
    )

    transmitted = captured["payload"]["messages"][1]["content"]
    assert result.succeeded is True
    assert "12345678" not in transmitted
    assert "user@example.com" not in transmitted
    assert "[CIN]" in transmitted
    assert "[EMAIL]" in transmitted


def test_missing_token_uses_degraded_mode_without_network(monkeypatch) -> None:
    def forbidden_post(*args, **kwargs):
        raise AssertionError("Network must not be called")

    monkeypatch.setattr(llm_module, "_post_json", forbidden_post)
    question = "Bonjour"
    result = generate_answer(
        question,
        analyze_message(question),
        [],
        LLMConfig(provider="huggingface", model="test/model"),
    )

    assert result.succeeded is False
    assert result.error == "missing_configuration"


def test_malformed_provider_response_uses_degraded_mode(monkeypatch) -> None:
    monkeypatch.setattr(llm_module, "_post_json", lambda *args: {"error": "unavailable"})
    question = "Bonjour"
    result = generate_answer(question, analyze_message(question), [], _configured())

    assert result.succeeded is False
    assert result.message is None
