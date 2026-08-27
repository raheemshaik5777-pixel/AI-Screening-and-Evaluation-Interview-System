from __future__ import annotations

import os
from pathlib import Path

from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent
ENV_PATH = BASE_DIR / ".env"
INSTANCE_DIR = BASE_DIR / "instance"

load_dotenv(ENV_PATH)
INSTANCE_DIR.mkdir(parents=True, exist_ok=True)


def _env(name: str, default: str = "") -> str:
    return os.getenv(name, default).strip()


class Config:
    """Application configuration loaded from environment variables."""

    SECRET_KEY = _env("SECRET_KEY", "change-me-in-production")
    GEMINI_API_KEY = _env("GEMINI_API_KEY")

    DATABASE = str(Path(_env("DATABASE_PATH")) if _env("DATABASE_PATH") else INSTANCE_DIR / "interview.db")

    ADMIN_USER = _env("ADMIN_USER", "admin")
    ADMIN_PASS = _env("ADMIN_PASS", "change-me")

    MODEL_PATH = str(BASE_DIR / "yolov8n.pt")
    FACE_CASCADE_PATH = str(BASE_DIR / "haarcascade_frontalface_default.xml")

    PHONE_CONFIDENCE = float(_env("PHONE_CONFIDENCE", "0.35"))
    MAX_QUESTIONS = int(_env("MAX_QUESTIONS", "6"))
