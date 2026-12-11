"""Work out every figure the outputs show, in one place, so all outputs agree."""

from datetime import date
from dataclasses import dataclass, field

from register import AS_AT, load
from register.duplicates import check
from register.spend_link import SpendLink
from register.tiering import REVIEW_MONTHS, ROUTES, TIERS, tier_for


@dataclass
class Summary:
    register: list[dict]
    link: SpendLink
    intake: list[dict]
    as_at = AS_AT
    tier_counts: dict = field(default_factory=dict)
    overdue: list[dict] = field(default_factory=list)
    pending: list[dict] = field(default_factory=list)
    no_invoice: list[dict] = field(default_factory=list)
    routes = ROUTES
    review_months = REVIEW_MONTHS


def intake_results(requests: list[dict], register: list[dict]) -> list[dict]:
    out = []
    for r in requests:
        t = tier_for(r)
        d = check(r, register)
        out.append({**r, "tier": t.tier, "tier_reasons": "; ".join(t.reasons), "approval_route": t.route,
                    "review_months": t.review_months, "duplicate_flag": "Yes" if d.flagged else "No",
                    "duplicate_of": ", ".join(d.matches), "duplicate_reasons": " | ".join(d.reasons)})
    return out


def build(register: list[dict], link: SpendLink, requests: list[dict]) -> Summary:
    order = {t: i for i, t in enumerate(TIERS)}
    register = sorted(register, key=lambda e: (order[e["tier"]], e["id"]))
    s = Summary(register, link, intake_results(requests, register))
    s.tier_counts = {t: sum(1 for e in register if e["tier"] == t) for t in TIERS}
    # Most urgent first: highest tier, then longest overdue.
    s.overdue = sorted([e for e in register if e["status"] == "Review overdue"],
                       key=lambda e: (order[e["tier"]], -e["days_overdue"]))
    s.pending = [e for e in register if e["status"] == "Approval pending"]
    s.no_invoice = [e for e in register if e["no_invoice"]]
    return s


def nzd(x: float) -> str:
    return f"NZ${x:,.0f}"


def gaps_line(s: "Summary") -> str:
    """The gaps the register still has open, so 'closed' is never read as 'finished'."""
    high = sum(1 for x in s.pending if x["tier"] == "High")
    pending = f"{len(s.pending)} tools are in use without approval"
    if s.pending and high == len(s.pending):
        pending += " (both High risk)" if high == 2 else " (all High risk)"
    elif high:
        pending += f" ({high} High risk)"
    return f"Unowned spend is closed, but {pending} and {len(s.overdue)} reviews are overdue."


def month_name(month: str) -> str:
    """'2026-11' -> 'November 2026'."""
    return date.fromisoformat(f"{month}-01").strftime("%B %Y")


def nice_date(d) -> str:
    return f"{d.day} {d:%B %Y}" if d else ""


__all__ = ["Summary", "build", "intake_results", "nzd", "nice_date", "load"]
