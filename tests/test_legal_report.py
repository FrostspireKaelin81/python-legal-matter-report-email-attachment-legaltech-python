from datetime import date

from src.legal_report import MatterIntake, decide_delivery


def test_deadline_follow_up_wins_when_unsigned_and_due():
    matter = MatterIntake("MAT-7", "Acme", "legal@example.com", "unsigned", date(2026, 10, 24))

    decision = decide_delivery(matter, date(2026, 10, 24))

    assert decision.action == "send_follow_up"
