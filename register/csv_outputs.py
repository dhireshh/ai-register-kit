"""register_actions.csv (the only output with names) and intake_results.csv."""

import csv
from pathlib import Path

from register import LABEL
from register.summary import Summary, nice_date


def _write(path: Path, header_lines: list[str], columns: list[str], rows: list[dict]) -> None:
    with open(path, "w", newline="") as f:
        for line in header_lines:
            f.write(f"# {line}\n")
        w = csv.DictWriter(f, columns, extrasaction="ignore")
        w.writeheader()
        w.writerows(rows)


def action_for(e: dict) -> str:
    if e["status"] == "Approval pending":
        return "In use without approval: get approval (see approver column) or stop using it"
    if e["status"] == "Review overdue":
        return f"Review overdue by {e['days_overdue']} days: complete the review now"
    return f"Review due {nice_date(e['next_review'])}"


def register_actions(s: Summary, path: Path) -> None:
    urgency = {"Approval pending": 0, "Review overdue": 1, "Up to date": 2}
    rows = []
    for e in sorted(s.register, key=lambda e: (urgency[e["status"]], -e["days_overdue"],
                                                e["next_review"] or s.as_at, e["id"])):
        rows.append({"id": e["id"], "tool": e["tool_name"], "owner_team": e["owner_team"],
                     "business_owner": e["business_owner"], "tier": e["tier"], "status": e["status"],
                     "next_review": e["next_review"].isoformat() if e["next_review"] else "",
                     "days_overdue": e["days_overdue"] or "", "next_action": action_for(e),
                     "approver": e["approval_route"]})
    _write(path, [LABEL, f"Register actions as at {s.as_at.isoformat()}. One row per register entry, most urgent first.",
                  "Contains staff names: for the register administrator only. Not for board packs."],
           ["id", "tool", "owner_team", "business_owner", "tier", "status", "next_review", "days_overdue",
            "next_action", "approver"], rows)


def intake_results(s: Summary, path: Path) -> None:
    rows = [{**r, "review_every_months": r["review_months"]} for r in s.intake]
    _write(path, [LABEL, "Sample intake requests with their tier, approval route and duplicate check."],
           ["request_id", "submitted_on", "tool_name", "vendor", "owner_team", "cost_nzd_month", "tier",
            "tier_reasons", "approval_route", "review_every_months", "duplicate_flag", "duplicate_of",
            "duplicate_reasons"], rows)
