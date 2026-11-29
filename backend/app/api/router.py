from fastapi import APIRouter

from app.api.routes import chat, health, lots, voice, zones, touhemi

api_router = APIRouter()
api_router.include_router(health.router, tags=["health"])
api_router.include_router(zones.router, prefix="/zones", tags=["zones"])
api_router.include_router(lots.router, prefix="/lots", tags=["lots"])
api_router.include_router(chat.router, prefix="/chat", tags=["chat"])
api_router.include_router(voice.router, prefix="/voice", tags=["voice"])


api_router.include_router(touhemi.router, prefix="/touhemi", tags=["touhemi"])
