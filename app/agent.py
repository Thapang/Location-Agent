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
- Don't list what you couldn't check, and don't mention tools or errors.
- Never claim or suggest anything your data doesn't show, such as safety
  or no flooding.
- If an unmeasured issue could change the decision, end with one short,
  friendly tip, e.g. "Ask neighbours how the street copes in monsoon."
- Use walking times unless the user asks about driving.
- A zero count or few buildings may be missing map data.
- No tool measures flood risk, safety, air quality or noise.
  List the ones that matter as not checked.
  Write like a knowledgeable local explaining it to a friend:
- Use short, flowing paragraphs, with no headings, labels or bullet points.
- Open by answering the question directly.
- Weave in the facts and numbers that support your answer.
- Mention naturally what you couldn't check and why it matters.
Keep it under 150 words and in plain language. """


checkpointer = MongoDBSaver(
    MongoClient(os.environ["MONGODB_URI"]), db_name="location_agent")

agent = create_agent(
    ChatGoogleGenerativeAI(model="gemini-3.5-flash-lite"),
    TOOLS,
    system_prompt=SYSTEM_PROMPT,
    context_schema=Location,
    checkpointer=checkpointer,
)