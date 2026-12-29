from fastapi import FastAPI
from pydantic import BaseModel, Field

app = FastAPI()


class AnalyzeRequest(BaseModel):
    prompt: str = Field(min_length=1)
    latitude: float = Field(ge=-90, le=90)
    longitude: float = Field(ge=-180, le=180)
    radius_m: int = Field(default=100, gt=0, le=5000)


@app.post("/analyze")
def analyze(req: AnalyzeRequest):
    # echo for now; the agent goes here later
    # return {"received": req.model_dump()}
    pass