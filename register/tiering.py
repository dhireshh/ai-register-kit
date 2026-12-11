"""Risk tiering for an AI tool, from its intake answers.

High:   anything from the sensitive list, or makes or informs decisions about people,
        or personal information stored offshore by a vendor that trains on customer data.
Medium: personal information (not sensitive), or customer-facing.
Low:    everything else (no personal information, internal use only).

"Not sure" counts as the riskier answer: Yes for personal information, sensitive
information and vendor training, and offshore for data location (Assumption).
"""

from dataclasses import dataclass, field

TIERS = ("High", "Medium", "Low")

# Approval route and review interval by tier. The intervals are assumptions, not rules from a source.
ROUTES = {
    "Low": "Team manager approves.",
    "Medium": "Finance manager approves the cost; privacy officer checks data use.",
    "High": "Privacy officer checks first; leadership team approves before purchase.",
}
REVIEW_MONTHS = {"Low": 12, "Medium": 6, "High": 3}


def _yes(value) -> bool:
    """Yes, or Not sure, counts as yes."""
    v = str(value or "").strip().lower()
    return v in ("yes", "not sure", "true", "y")


def _offshore(location) -> bool:
    """Anything other than New Zealand counts as offshore, including Not sure or blank."""
    return str(location or "").strip().lower() not in ("new zealand", "nz")


def _customer_facing(audience) -> bool:
    return "customer" in str(audience or "").lower() or "public" in str(audience or "").lower()


@dataclass
class TierResult:
    tier: str
    reasons: list[str] = field(default_factory=list)

    @property
    def route(self) -> str:
        return ROUTES[self.tier]

    @property
    def review_months(self) -> int:
        return REVIEW_MONTHS[self.tier]


def tier_for(answers: dict) -> TierResult:
    """Return the tier and the plain-English reasons for it."""
    personal = _yes(answers.get("personal_info"))
    high = []
    if _yes(answers.get("sensitive_info")):
        high.append("data includes something from the sensitive list")
    if _yes(answers.get("decisions_about_people")):
        high.append("makes or informs decisions about people")
    if personal and _offshore(answers.get("vendor_data_location")) and _yes(answers.get("vendor_trains")):
        high.append("personal information stored offshore by a vendor that may train on it")
    if high:
        return TierResult("High", high)

    medium = []
    if personal:
        medium.append("includes personal information")
    if _customer_facing(answers.get("output_audience")):
        medium.append("customers see the output")
    if medium:
        return TierResult("Medium", medium)

    return TierResult("Low", ["no personal information and staff use only"])
