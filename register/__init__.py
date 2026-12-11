"""AI register and intake kit for Ashby Garden Supplies. Fictional company. Synthetic data."""

from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
LABEL = "Fictional company. Synthetic data."
COMPANY = "Ashby Garden Supplies"

# The register is judged as at this fixed date, so the demo gives the same result every run.
# It is the day after the last month in build 1's data (November 2026).
AS_AT = date(2026, 12, 1)
