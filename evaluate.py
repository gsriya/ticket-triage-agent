"""Train on synthetic tickets, test on unseen ones, compare with a keyword-rule baseline."""
import json
import statistics

from triage.agent import TriageAgent
from triage.data import make_tickets

KEYWORDS = {"it": ["password", "log in", "vpn", "laptop", "keyboard"],
            "hr": ["leave", "holiday", "payslip", "salary", "payday"],
            "finance": ["expense", "invoice", "receipt", "purchase order"],
            "support": ["passenger", "customer", "app"],
            "qa": ["test", "release", "staging", "regression"]}


def keyword_team(text):
    t = text.lower()
    scores = {team: sum(k in t for k in kws) for team, kws in KEYWORDS.items()}
    best = max(scores, key=scores.get)
    return best if scores[best] else "it"


def main():
    train, test = make_tickets(2000, seed=1), make_tickets(600, seed=2)
    agent = TriageAgent().fit(train)
    res = [agent.handle(t["text"]) for t in test]

    team_acc = sum(r.team == t["team"] for r, t in zip(res, test)) / len(test)
    base_acc = sum(keyword_team(t["text"]) == t["team"] for t in test) / len(test)
    auto = [(r, t) for r, t in zip(res, test) if r.action == "auto_reply"]
    auto_ok = sum(r.team == t["team"] and r.article == t["article"] for r, t in auto)
    wrong = [(r, t) for r, t in zip(res, test) if r.team != t["team"]]
    caught = sum(r.action == "escalate" for r, t in wrong)
    urgent = [(r, t) for r, t in zip(res, test) if t["priority"] == "urgent"]
    vague = [(r, t) for r, t in zip(res, test) if "something is not working" in t["text"]]

    out = {
        "test_tickets": len(test),
        "team_accuracy": round(team_acc, 3),
        "keyword_baseline_accuracy": round(base_acc, 3),
        "auto_reply_rate": round(len(auto) / len(test), 3),
        "auto_reply_correct": round(auto_ok / len(auto), 3),
        "routing_errors_caught_by_escalation": f"{caught}/{len(wrong)}",
        "urgent_recall": round(sum(r.priority == "urgent" for r, _ in urgent) / len(urgent), 3),
        "vague_tickets_escalated": f"{sum(r.action == 'escalate' for r, _ in vague)}/{len(vague)}",
        "median_ms_per_ticket": round(statistics.median(r.ms for r in res), 2),
    }
    from triage.unseen import UNSEEN
    u = [(agent.handle(text), team, art) for text, team, art in UNSEEN]
    u_auto = [(r, team, art) for r, team, art in u if r.action == "auto_reply"]
    out["unseen_wording"] = {
        "tickets": len(u),
        "team_accuracy": round(sum(r.team == team for r, team, _ in u) / len(u), 3),
        "auto_reply_rate": round(len(u_auto) / len(u), 3),
        "auto_reply_correct": f"{sum(r.team == team and r.article == art for r, team, art in u_auto)}/{len(u_auto)}",
        "wrong_team_escalated": f"{sum(r.action == 'escalate' for r, team, _ in u if r.team != team)}/{sum(r.team != team for r, team, _ in u)}",
    }
    print(json.dumps(out, indent=2))
    json.dump(out, open("docs/results.json", "w"), indent=2)
    ex = res[0]
    print("\nexample:", test[0]["text"], "\n", "\n ".join(ex.trace))


if __name__ == "__main__":
    main()
