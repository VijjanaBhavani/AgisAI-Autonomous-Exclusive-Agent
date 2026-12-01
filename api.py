from fastapi import FastAPI
from pydantic import BaseModel
from agent_brain import run_agis_agent

app = FastAPI(title="AgisAI")


class MissedCall(BaseModel):
    caller_number: str
    call_time: str  # format HH:MM


@app.get("/")
def home():
    return {"status": "AgisAI is running"}


@app.post("/missed-call")
async def missed_call(data: MissedCall):
    decision = await run_agis_agent(data.caller_number, data.call_time)
    return {"caller": data.caller_number, "decision": decision}