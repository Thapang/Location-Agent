import json
from uuid import uuid4

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

from app.agent import agent
from app.context import Location

app = FastAPI()


class AnalyzeRequest(BaseModel):
    prompt: str = Field(min_length=1)
    latitude: float = Field(ge=-90, le=90)
    longitude: float = Field(ge=-180, le=180)
    radius_m: int = Field(default=500, ge=100, le=1000)
    session_id: str | None = None


@app.post("/analyze")
def analyze(req: AnalyzeRequest):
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

    return {"session_id": session_id, "answer": messages[-1].text, "data": data}