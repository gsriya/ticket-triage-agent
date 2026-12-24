"""Ticket triage agent.

Steps for every ticket:
  1. classify the team and the priority (TF-IDF + logistic regression)
  2. retrieve the best knowledge-base article (TF-IDF cosine similarity)
  3. decide: if the model is unsure, or no article matches well, escalate to a human
     with the reason; otherwise route the ticket and draft a reply from the article
Every step is written to a trace so a person can see why the agent did what it did.
"""
import time
from dataclasses import dataclass, field

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics.pairwise import cosine_similarity

from .kb import KB


@dataclass
class Result:
    team: str
    priority: str
    action: str            # "auto_reply" or "escalate"
    article: str | None
    reply: str | None
    confidence: float
    trace: list = field(default_factory=list)
    ms: float = 0.0


class TriageAgent:
    def __init__(self, team_threshold=0.6, kb_threshold=0.15):
        self.team_threshold = team_threshold
        self.kb_threshold = kb_threshold

    def fit(self, tickets):
        texts = [t["text"] for t in tickets]
        self.vec = TfidfVectorizer(ngram_range=(1, 2), sublinear_tf=True, min_df=1)
        X = self.vec.fit_transform(texts)
        self.team_clf = LogisticRegression(max_iter=2000, C=5).fit(X, [t["team"] for t in tickets])
        self.prio_clf = LogisticRegression(max_iter=2000, C=5, class_weight="balanced").fit(X, [t["priority"] for t in tickets])
        # article index: KB text plus the training tickets for each article
        docs = {a: [txt] for a, txt in KB.items()}
        for t in tickets:
            docs[t["article"]].append(t["text"])
        self.kb_ids = list(docs)
        self.kb_vec = TfidfVectorizer(ngram_range=(1, 2), sublinear_tf=True).fit([" ".join(v) for v in docs.values()])
        self.kb_mat = self.kb_vec.transform([" ".join(v) for v in docs.values()])
        return self

    def handle(self, text):
        t0 = time.perf_counter()
        trace = []
        x = self.vec.transform([text])
        probs = self.team_clf.predict_proba(x)[0]
        i = probs.argmax()
        team, conf = self.team_clf.classes_[i], float(probs[i])
        priority = self.prio_clf.predict(x)[0]
        trace.append(f"classify: team={team} ({conf:.2f}), priority={priority}")

        sims = cosine_similarity(self.kb_vec.transform([text]), self.kb_mat)[0]
        j = sims.argmax()
        article, score = self.kb_ids[j], float(sims[j])
        trace.append(f"retrieve: article={article} (similarity {score:.2f})")

        reasons = []
        if conf < self.team_threshold:
            reasons.append(f"team confidence {conf:.2f} below {self.team_threshold}")
        if score < self.kb_threshold:
            reasons.append(f"no article matches well ({score:.2f})")
        if article not in _articles_for(team):
            reasons.append(f"article '{article}' does not belong to team '{team}'")

        if reasons:
            action, reply = "escalate", None
            trace.append("decide: escalate to a human because " + "; ".join(reasons))
        else:
            action = "auto_reply"
            reply = ("[URGENT] " if priority == "urgent" else "") + KB[article]
            trace.append(f"decide: route to {team} and draft reply from '{article}'")
        return Result(team, priority, action, article if action == "auto_reply" else None,
                      reply, conf, trace, (time.perf_counter() - t0) * 1000)


def _articles_for(team):
    from .data import TEAMS
    return TEAMS[team]
