"""FastAPI application entry point."""

import logging
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import settings
from app.database import init_db

# Routers
from app.routes.hcps import router as hcps_router
from app.routes.interactions import router as interactions_router
from app.routes.chat import router as chat_router


# ===============================
# Logging Configuration
# ===============================
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s — %(message)s",
)
logger = logging.getLogger(__name__)


# ===============================
# FastAPI App Initialization
# ===============================
app = FastAPI(
    title="HCP CRM — AI-First Interaction Logger",
    description="Log and manage Healthcare Professional interactions via form or AI chat.",
    version="1.0.0",
)


# ===============================
# CORS Configuration
# ===============================
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS or ["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ===============================
# API Routes (WITH /api PREFIX)
# ===============================
app.include_router(hcps_router, prefix="/api")
app.include_router(interactions_router, prefix="/api")
app.include_router(chat_router, prefix="/api")


# ===============================
# Startup Event
# ===============================
@app.on_event("startup")
def on_startup():
    init_db()
    logger.info("🚀 HCP CRM API started successfully")


# ===============================
# Health Check
# ===============================
@app.get("/api/health")
def health():
    return {"status": "ok"}


# ===============================
# Root Endpoint
# ===============================
@app.get("/")
def root():
    return {"message": "HCP CRM API is running"}