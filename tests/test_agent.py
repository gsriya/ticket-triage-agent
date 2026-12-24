from fastapi.testclient import TestClient

from triage.agent import TriageAgent
from triage.data import make_tickets

agent = TriageAgent().fit(make_tickets(800, seed=1))


def test_routes_clear_ticket_and_drafts_reply():
    r = agent.handle("Hi team, can't log in to my laptop Thanks")
    assert r.team == "it" and r.action == "auto_reply" and r.article == "pw_reset"
    assert r.reply and r.trace


def test_vague_ticket_is_escalated():
    r = agent.handle("something is not working, can someone look")
    assert r.action == "escalate" and r.reply is None


def test_urgent_flag():
    r = agent.handle("passenger says their assistance booking disappeared, passenger is stranded at the station")
    assert r.priority == "urgent" and r.team == "support"


def test_api():
    from triage.serve import app
    c = TestClient(app)
    assert c.get("/health").json()["status"] == "ok"
    out = c.post("/triage", json={"text": "how do I claim travel expenses"}).json()
    assert out["team"] == "finance" and "trace" in out
