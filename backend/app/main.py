from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from app.api.routes import router
from app.core.config import get_settings
from app.infrastructure.db.session import init_db

settings = get_settings()
frontend_root = Path(__file__).resolve().parents[2] / "frontend"
frontend_dist = frontend_root / "dist"
static_dir = frontend_dist if frontend_dist.exists() else frontend_root

app = FastAPI(title=settings.app_name, version="1.0.0")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
app.include_router(router, prefix="/api")
app.mount("/", StaticFiles(directory=str(static_dir), html=True), name="frontend")


@app.on_event("startup")
def startup() -> None:
    init_db()
