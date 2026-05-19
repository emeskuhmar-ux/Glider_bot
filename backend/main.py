from fastapi import FastAPI
from pydantic import BaseModel
from .agent import GliderDesignAgent

app = FastAPI()
agent = GliderDesignAgent()

class MissionRequest(BaseModel):
    description: str

@app.post("/design")
def design_glider(request: MissionRequest):
    report = agent.design_mission(request.description)
    return report

@app.get("/health")
def health():
    return {"status": "ok"}
