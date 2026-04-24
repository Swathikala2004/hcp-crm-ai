"""AI Chat route — handles conversational interaction logging via LangGraph agent."""

import logging
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database import get_db
from app.schemas import ChatMessage, ChatResponse
from app.agent.graph import run_agent

# -----------------------------------
# Logger
# -----------------------------------
logger = logging.getLogger(__name__)

# -----------------------------------
# Router (NO /api here)
# -----------------------------------
router = APIRouter(
    prefix="/chat",
    tags=["AI Chat"]
)

# -----------------------------------
# Chat Endpoint
# -----------------------------------
@router.post("/", response_model=ChatResponse)
async def chat(message: ChatMessage, db: Session = Depends(get_db)):
    """
    Conversational AI endpoint.

    This uses LangGraph agent to:
    - Log interactions
    - Edit interactions
    - Suggest follow-ups
    - Extract structured data from chat
    """

    try:
        result = await run_agent(
            user_message=message.message,
            interaction_id=message.interaction_id,
            db=db,
        )

        return result

    except Exception as e:
        logger.error("Agent error: %s", str(e))

        return ChatResponse(
            reply="Sorry, something went wrong while processing your request.",
            suggestions=[
                "Try rephrasing your message",
                "Use the form to log interaction manually",
                "Check if backend is running properly"
            ],
        )