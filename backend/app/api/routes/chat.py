from fastapi import APIRouter

from app.schemas.chat import ChatRequest, ChatResponse

router = APIRouter()


@router.post("", response_model=ChatResponse)
def chat(request: ChatRequest) -> ChatResponse:
    """Temporary deterministic fallback until the agent workstream is integrated."""
    return ChatResponse(
        message="Décrivez la région, la surface et votre activité pour commencer.",
        language=request.language or "fr",
        intent="qualify_project",
        results=[],
        sources=[],
        degraded_mode=True,
    )

