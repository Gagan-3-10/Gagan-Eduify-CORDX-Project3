"""Central configuration. Values come from environment variables (see .env.example)."""
import os
from pathlib import Path

from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent
load_dotenv(BASE_DIR / ".env")


def _float(name: str, default: float) -> float:
    try:
        return float(os.getenv(name, default))
    except ValueError:
        return default


class Config:
    SECRET_KEY = os.getenv("SECRET_KEY", "dev-only-change-me")
    PORT = int(os.getenv("PORT", "5000"))
    DEBUG = os.getenv("FLASK_DEBUG", "0") == "1"

    DATABASE_PATH = os.getenv("DATABASE_PATH", str(BASE_DIR / "data" / "cordx.db"))
    KNOWLEDGE_DIR = os.getenv("KNOWLEDGE_DIR", str(BASE_DIR / "knowledge_base"))
    FRONTEND_DIR = str(BASE_DIR / "frontend")

    LLM_PROVIDER = os.getenv("LLM_PROVIDER", "none").strip().lower()
    LLM_API_KEY = os.getenv("LLM_API_KEY", "").strip()
    LLM_MODEL = os.getenv("LLM_MODEL", "").strip()
    LLM_BASE_URL = os.getenv("LLM_BASE_URL", "").strip()
    LLM_TIMEOUT = _float("LLM_TIMEOUT", 60)

    EMBEDDING_BACKEND = os.getenv("EMBEDDING_BACKEND", "tfidf").strip().lower()
    KB_CONFIDENCE_THRESHOLD = _float("KB_CONFIDENCE_THRESHOLD", 0.30)

    MAX_MESSAGE_CHARS = 8000
    HISTORY_WINDOW = 10
