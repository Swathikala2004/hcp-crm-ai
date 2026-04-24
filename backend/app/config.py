"""Application configuration."""

import os
from dotenv import load_dotenv

load_dotenv()


class Settings:
    def __init__(self):
        # -----------------------------
        # Database
        # -----------------------------
        self.DATABASE_URL: str = os.getenv(
            "DATABASE_URL",
            "sqlite:///./hcp_crm.db"
        )

        # -----------------------------
        # Groq AI
        # -----------------------------
        self.GROQ_API_KEY: str = os.getenv("GROQ_API_KEY", "")

        # ✅ FIXED MODEL (important)
        self.GROQ_MODEL: str = os.getenv(
            "GROQ_MODEL",
            "llama-3.1-8b-instant"
        )

        self.GROQ_MODEL_LARGE: str = os.getenv(
            "GROQ_MODEL_LARGE",
            "llama-3.3-70b-versatile"
        )

        # -----------------------------
        # CORS
        # -----------------------------
        self.CORS_ORIGINS: list = os.getenv(
            "CORS_ORIGINS",
            "http://localhost:3000,http://localhost:5173"
        ).split(",")

        # -----------------------------
        # Validation (🔥 IMPORTANT)
        # -----------------------------
        if not self.GROQ_API_KEY:
            raise ValueError("GROQ_API_KEY is required")


# Singleton
settings = Settings()