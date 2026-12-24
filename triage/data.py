"""Synthetic internal service-desk tickets for a transport-accessibility company.

Each ticket gets a team (where it should be routed), a priority and the id of the
knowledge-base article that answers it. The data is synthetic: phrases are mixed,
some tickets mention two topics and some are vague, so the task is not trivial.
"""
import random

TEAMS = {
    "it": {
        "pw_reset": ["can't log in to my laptop", "locked out of my account after too many attempts",
                     "password expired and I can't sign in", "forgot my password for the admin portal"],
        "vpn": ["vpn keeps disconnecting", "can't connect to the vpn from home",
                "remote access is down for me", "vpn says certificate invalid"],
        "new_laptop": ["my laptop is very slow and overheating", "need a replacement laptop, screen cracked",
                       "keyboard on my work laptop stopped working"],
    },
    "hr": {
        "leave": ["how do I book annual leave", "want to request holiday next month",
                  "how many leave days do I have left", "need to take compassionate leave"],
        "payroll": ["my payslip looks wrong this month", "overtime missing from my salary",
                    "when is payday this month", "tax code on my payslip seems incorrect"],
    },
    "finance": {
        "expenses": ["how do I claim travel expenses", "expense claim rejected, not sure why",
                     "submitted receipts for train tickets but not reimbursed"],
        "invoice": ["supplier says invoice is unpaid", "need a purchase order raised for a vendor",
                    "invoice from rail operator has the wrong amount"],
    },
    "support": {
        "booking": ["passenger says their assistance booking disappeared", "customer can't find their booked assistance in the app",
                    "assistance request not showing for station staff", "passenger booked help but nobody met them"],
        "app_bug": ["app crashes when passenger opens journey details", "Passenger Assistance app won't load on android",
                    "staff app shows blank screen after update"],
    },
    "qa": {
        "test_fail": ["regression tests failing on the booking service", "nightly test run is red since yesterday",
                      "end-to-end tests flaky on the checkout flow"],
        "release": ["release candidate has a bug in notifications", "found an issue in staging before release",
                    "accessibility check failing on the new screen"],
    },
}

URGENT = ["passenger is stranded at the station", "urgent, train leaves in 20 minutes", "blocking the release today",
          "can't work at all", "customer is waiting on the platform", "production is affected"]
OPENERS = ["Hi team,", "Hello,", "Hey,", "", "Morning,", "Quick one:"]
CLOSERS = ["Thanks", "Cheers", "Any help appreciated", "", "Thank you!"]
NOISE = ["sorry if this is the wrong place", "not sure who to ask", "this happened again",
         "my manager asked me to raise it", "", ""]


def make_ticket(rng):
    team = rng.choice(list(TEAMS))
    article = rng.choice(list(TEAMS[team]))
    body = rng.choice(TEAMS[team][article])
    urgent = rng.random() < 0.2
    parts = [rng.choice(OPENERS), body, rng.choice(NOISE)]
    if urgent:
        parts.append(rng.choice(URGENT))
    if rng.random() < 0.15:  # mention a second, unrelated topic to make routing harder
        t2 = rng.choice([t for t in TEAMS if t != team])
        a2 = rng.choice(list(TEAMS[t2]))
        parts.append("also, separately: " + rng.choice(TEAMS[t2][a2]).split()[0] + " " + " ".join(rng.choice(TEAMS[t2][a2]).split()[1:3]))
    if rng.random() < 0.1:  # vague ticket
        parts = [rng.choice(OPENERS), "something is not working, can someone look", rng.choice(NOISE)]
    parts.append(rng.choice(CLOSERS))
    text = " ".join(p for p in parts if p)
    return {"text": text, "team": team, "priority": "urgent" if urgent else "normal", "article": article}


def make_tickets(n, seed=0):
    rng = random.Random(seed)
    return [make_ticket(rng) for _ in range(n)]
