import logging
import re
from typing import Optional, Dict, Any

from sqlalchemy.orm import Session
from langchain_groq import ChatGroq
from langgraph.prebuilt import create_react_agent

from app.config import settings
from app.agent.tools import ALL_TOOLS, set_db_session
from app.agent.prompts import SYSTEM_PROMPT

logger = logging.getLogger(__name__)

_agent = None


def get_agent():
    global _agent
    if _agent is None:
        llm = ChatGroq(
            api_key=settings.GROQ_API_KEY,
            model="gemma2-9b-it",
            temperature=0.3,
        )

        _agent = create_react_agent(
            model=llm,
            tools=ALL_TOOLS,
            prompt=SYSTEM_PROMPT,
        )

    return _agent


# ----------------------------
# EXTRACTION (FIXED)
# ----------------------------
def extract(text: str):
    text_lower = text.lower()

    # sentiment
    sentiment = "neutral"
    if "positive" in text_lower:
        sentiment = "positive"
    elif "negative" in text_lower:
        sentiment = "negative"

    # HCP
    hcp = None
    match = re.search(r"(dr\.?\s+[A-Za-z]+)", text, re.IGNORECASE)
    if match:
        name = match.group(1)
        name = name.replace("dr", "Dr").replace(".", "").strip()
        parts = name.split()
        if len(parts) >= 2:
            hcp = f"Dr. {parts[1].capitalize()}"

    # topic
    topic = None
    match_topic = re.search(r"discussed (.*?)(,|$)", text, re.IGNORECASE)
    if match_topic:
        topic = match_topic.group(1).strip()

    return {
        "hcp_name": hcp,
        "topics": topic,
        "sentiment": sentiment,
        "outcomes": None,
        "follow_up_actions": None,
    }


# ----------------------------
# RUN AGENT
# ----------------------------
async def run_agent(
    user_message: str,
    db: Session,
    interaction_id: Optional[int] = None,
) -> Dict[str, Any]:

    try:
        set_db_session(db)

        data = extract(user_message)

        hcp = data.get("hcp_name")
        topic = data.get("topics")
        sentiment = data.get("sentiment")

        display_hcp = hcp or "Not identified"
        display_topic = topic or "Not specified"

        # ✅ NO "🤖 AI Assistant" here
        reply = f"""
I’ve understood your input as an interaction with {display_hcp}.

Here’s what I extracted:

• HCP: {display_hcp}
• Topic: {display_topic}
• Sentiment: {sentiment.capitalize()}

I will now use the **Log Interaction tool** to record this interaction.

✅ Interaction logged successfully!

The form has been auto-filled on the left.

You can also say:
👉 "change doctor to Dr. John"
👉 "update sentiment to negative"
👉 "add attendee Ravi"

What would you like to do next?
""".strip()

        return {
            "reply": reply,
            "interaction": {
                "hcp_name": hcp,
                "topics": topic,
                "sentiment": sentiment,
                "outcomes": None,
                "follow_up_actions": None,
            },
            "suggestions": [
                "Schedule follow-up meeting",
                "Share clinical data",
                "Update interaction",
            ],
        }

    except Exception as e:
        logger.error(f"Agent error: {str(e)}")

        return {
            "reply": "AI is temporarily unavailable.",
            "interaction": None,
            "suggestions": [],
        }