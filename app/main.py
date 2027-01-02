import json
import os
from uuid import uuid4

from fastapi import FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from slowapi import Limiter, _rate_limit_exceeded_handler
from slowapi.errors import RateLimitExceeded
from slowapi.util import get_remote_address

from app.agent import agent
from app.charts import build_charts
from app.context import Location

limiter = Limiter(key_func=get_remote_address)

app = FastAPI()
app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[os.getenv("FRONTEND_URL", "http://localhost:5173")],
    allow_methods=["*"],
    allow_headers=["*"],
)


class AnalyzeRequest(BaseModel):
    prompt: str = Field(min_length=1, max_length=500)
    latitude: float = Field(ge=-90, le=90)
    longitude: float = Field(ge=-180, le=180)
    radius_m: int = Field(default=500, ge=100, le=1000)
    session_id: str | None = Field(default=None, max_length=64)


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/analyze")
@limiter.limit("200/day", key_func=lambda: "everyone")  # all users together
@limiter.limit("5/minute;50/day")                       # each IP
def analyze(request: Request, req: AnalyzeRequest):
    session_id = req.session_id or str(uuid4())
    try:
        result = agent.invoke(
            {"messages": [{"role": "user", "content": req.prompt}]},
            config={"configurable": {"thread_id": session_id},
                    "recursion_limit": 20},
            context=Location(req.latitude, req.longitude, req.radius_m),
        )
    except Exception as error:
        print("Agent failed:", error)
        raise HTTPException(502, "Analysis failed. Please try again.")

    messages = result["messages"]
    # only the tool results from this question, not earlier ones
    start = max(i for i, m in enumerate(messages) if m.type == "human")
    data = {}
    for m in messages[start:]:
        if m.type == "tool" and m.status != "error":
            value = json.loads(m.content)
            if "error" not in value:
                data[m.name] = value

    return {"session_id": session_id, "answer": messages[-1].text,
            "data": data, "charts": build_charts(data)}