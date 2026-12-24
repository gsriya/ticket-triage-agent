"""Hand-written tickets in wording the generator never uses, to test generalisation."""
UNSEEN = [
    ("my login stopped working after the weekend", "it", "pw_reset"),
    ("the remote connection to the office network keeps dropping", "it", "vpn"),
    ("work computer fan is really loud and it shuts down", "it", "new_laptop"),
    ("I'd like a few days off in March, where do I request it?", "hr", "leave"),
    ("I think I was underpaid for last month's extra shifts", "hr", "payroll"),
    ("how do I get my taxi fare back from the client visit", "finance", "expenses"),
    ("a vendor emailed saying we still owe them money", "finance", "invoice"),
    ("wheelchair user says no one came to help at the platform", "support", "booking"),
    ("the journey screen freezes for passengers on iphone", "support", "app_bug"),
    ("CI pipeline went red after the last merge", "qa", "test_fail"),
    ("screen reader can't read the new button labels in the build", "qa", "release"),
    ("can't get into my email, it says wrong credentials", "it", "pw_reset"),
    ("my sick pay isn't on my payslip", "hr", "payroll"),
    ("need sign-off to pay the station cleaning contractor", "finance", "invoice"),
    ("traveller's assistance request vanished from the system", "support", "booking"),
    ("integration tests time out every other run", "qa", "test_fail"),
]
