from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.router import api_router
from app.core.config import settings

app = FastAPI(
    title="AFI Assistants — Dalila & Touhemi",
    version="0.1.0",
    description="API commune des assistants Dalila et Touhemi de l'AFI.",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=list(dict.fromkeys([settings.frontend_origin, "http://localhost:5173", "http://127.0.0.1:5173"])),
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(api_router, prefix="/api/v1")

