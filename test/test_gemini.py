import os

from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI

load_dotenv()  # reads GOOGLE_API_KEY from your .env file

if not os.getenv("GOOGLE_API_KEY"):
    raise SystemExit("GOOGLE_API_KEY not found. Check your .env file.")

model = ChatGoogleGenerativeAI(model="gemini-3.5-flash-lite")
response = model.invoke("Reply with exactly: Gemini is working")
print(response.text)