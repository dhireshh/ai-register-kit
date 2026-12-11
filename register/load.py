"""Read the register and new requests, and work out each entry's tier and review status."""

import csv
from datetime import date
from pathlib import Path

import yaml

from register import AS_AT, ROOT
from register.tiering import tier_for

QUESTIONS = ROOT / "intake" / "questions.yaml"
REGISTER = ROOT / "data" / "register.csv"
NEW_REQUESTS = ROOT / "data" / "new_requests.csv"


def questions(path: Path = QUESTIONS) -> dict:
    return yaml.safe_load(path.read_text())


def read_csv(path: Path) -> list[dict]:
    with open(path, newline="") as f:
        return [dict(r) for r in csv.DictReader(f)]


def add_months(d: date, months: int) -> date:
    y, m = divmod(d.month - 1 + months, 12)
    year, month = d.year + y, m + 1
    days_in_month = [31, 29 if year % 4 == 0 and (year % 100 or year % 400 == 0) else 28,
                     31, 30, 31, 30, 31, 31, 30, 31, 30, 31][month - 1]
    return date(year, month, min(d.day, days_in_month))


def enrich(entry: dict, as_at: date = AS_AT) -> dict:
    """Add tier, route, cost, next review date and status to one register entry."""
    e = dict(entry)
    t = tier_for(e)
    e["tier"], e["tier_reasons"], e["approval_route"] = t.tier, "; ".join(t.reasons), t.route
    e["review_months"] = t.review_months
    e["cost"] = float(e.get("cost_nzd_month") or 0)
    e["no_invoice"] = e["cost"] == 0
    e["next_review"], e["days_overdue"] = None, 0
    if e.get("approval_status", "").lower() == "pending":
        e["status"] = "Approval pending"
    else:
        last = date.fromisoformat(e.get("last_review") or e.get("approved_on"))
        e["next_review"] = add_months(last, t.review_months)
        if e["next_review"] < as_at:
            e["status"] = "Review overdue"
            e["days_overdue"] = (as_at - e["next_review"]).days
        else:
            e["status"] = "Up to date"
    return e


def register(path: Path = REGISTER, as_at: date = AS_AT) -> list[dict]:
    return [enrich(r, as_at) for r in read_csv(path)]
