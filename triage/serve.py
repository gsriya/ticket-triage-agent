"""FastAPI service: POST /triage with {"text": "..."} returns the agent's decision and trace."""
from fastapi import FastAPI
from pydantic import BaseModel

from .agent import TriageAgent
from .data import make_tickets

app = FastAPI(title="ticket-triage-agent")
agent = TriageAgent().fit(make_tickets(2000, seed=1))


class Ticket(BaseModel):
    text: str


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/triage")
def triage(t: Ticket):
    r = agent.handle(t.text)
    return {"team": r.team, "priority": r.priority, "action": r.action, "article": r.article,
            "reply": r.reply, "confidence": round(r.confidence, 3), "trace": r.trace, "ms": round(r.ms, 2)}
