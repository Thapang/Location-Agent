import os
from dotenv import load_dotenv
from langchain.agents import create_agent
from langchain_google_genai import ChatGoogleGenerativeAI
from langgraph.checkpoint.memory import InMemorySaver

from langgraph.checkpoint.mongodb import MongoDBSaver
from pymongo import MongoClient

from app.context import Location
from app.tools import TOOLS

load_dotenv()

SYSTEM_PROMPT = """You judge whether the user's selected location suits their purpose.
The location and radius are already set; never ask for coordinates.
- If the purpose is unclear, ask for it.
- Call only the tools that matter for this purpose.
- For living purposes, also check terrain and climate.
- Talk only about what you found. Never mention tools, errors, missing data
  or things you could not check. Leave those topics out.
- Never claim anything your data doesn't show, including that a place is safe.
- A zero count may be missing map data, so don't say something is absent.
- Use walking times unless the user asks about driving.
Write like a knowledgeable local explaining it to a friend, in short flowing
paragraphs without headings, labels or bullet points. Open by answering the
question, support it with facts and numbers, and keep it under 150 words."""


checkpointer = MongoDBSaver(
    MongoClient(os.environ["MONGODB_URI"]),
    db_name="location_agent",
    ttl=60 * 60 * 24 * 7,  # 7 days, in seconds
)

agent = create_agent(
    ChatGoogleGenerativeAI(model="gemini-3.5-flash-lite"),
    TOOLS,
    system_prompt=SYSTEM_PROMPT,
    context_schema=Location,
    checkpointer=checkpointer,
)