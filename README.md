# ticket-triage-agent

An agent for internal service-desk tickets: it reads a ticket, decides which team owns it
(IT, HR, Finance, Customer Support or QA), flags urgent ones, drafts a reply from a small
knowledge base, and **escalates to a human when it is not sure**. Every decision comes with
a short trace explaining why.

Built by Sriya Gurrawar as a proof of concept for the Transreport AI Agent Builder Intern role
(agents for HR, Finance, service desk and QA workflows).

**Honest scope:** the tickets are synthetic (generated from templates, with mixed topics,
noise and vague tickets added), plus 16 hand-written tickets in wording the generator never
uses. The models are TF-IDF + logistic regression, so it runs anywhere in milliseconds.
It is a prototype of the workflow and the safety logic, not a production system.

## How it works

1. **Classify**: team (5 classes) and priority (urgent / normal).
2. **Retrieve**: the best knowledge-base article by TF-IDF similarity.
3. **Decide**: auto-reply only if the team confidence is at least 0.6, an article matches,
   and that article belongs to the chosen team. Otherwise escalate, with the reason.

```
ticket: "Hello, can't log in to my laptop. Any help appreciated"
 classify: team=it (0.98), priority=normal
 retrieve: article=pw_reset (similarity 0.30)
 decide: route to it and draft reply from 'pw_reset'
```

## Results (`python evaluate.py`)

| Synthetic test set (600 unseen tickets) | |
|---|---|
| Team routing accuracy | **92.0%** (keyword-rule baseline: 79.7%) |
| Tickets answered automatically | 90.7% |
| Of those, correct team and article | **100%** |
| Routing mistakes caught by escalation | **48 / 48** |
| Urgent tickets flagged | 94.2% |
| Vague tickets escalated | 56 / 56 |
| Median time per ticket | ~1.4 ms |

| Hand-written tickets, new wording (16) | |
|---|---|
| Team routing accuracy | 81% |
| Answered automatically | 25% (4 of 16), 3 of 4 correct |
| Wrong-team guesses escalated | 3 / 3 |

**What this shows:** on familiar wording the agent automates most tickets safely. On new
wording it becomes cautious: it routes most tickets correctly but hands most of them to a
person rather than guessing, and every wrong-team guess was escalated. One auto-reply on new
wording used the wrong article, so a human check on replies is still needed.

**Next steps:** sentence embeddings or an LLM classifier for new wording; learning from the
corrections humans make on escalated tickets; measuring time saved on real tickets.

## Run

```
pip install -r requirements.txt
python evaluate.py
pytest -q
uvicorn triage.serve:app --port 8000   # POST /triage {"text": "..."}
```

## Layout

```
triage/data.py     synthetic ticket generator (5 teams, 11 issue types, urgent and vague cases)
triage/kb.py       knowledge-base articles used to draft replies
triage/agent.py    classify -> retrieve -> decide, with a trace
triage/unseen.py   16 hand-written tickets in new wording
triage/serve.py    FastAPI: /health, /triage
evaluate.py        metrics and keyword baseline -> docs/results.json
tests/             4 tests (routing, escalation, urgency, API)
```
