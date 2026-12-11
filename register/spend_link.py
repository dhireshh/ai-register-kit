"""The link to build 1 (AI spend lens): which unowned AI spend does the register now own?

Build 1 records owners in its API key list (api_keys.json). A shared key with no person and
no owner is spend "with no named owner"; build 1 counts its usage cost in the value-check
headline. This module reads that list and the billing exports for the latest month, read
only, then matches each line to a register entry by key id (API keys) or tool name (seats).

When build 1 is not on this computer, it uses data/spend_lens_snapshot.csv, which this
module saves on every run where build 1 is found.
"""

import csv
import glob
import json
import os
import re
from collections import defaultdict
from dataclasses import dataclass, field
from pathlib import Path

import yaml

from register import ROOT

BUILD1 = Path(os.environ.get("SPEND_LENS_DIR", "~/dev/claude-code/ai-spend-lens")).expanduser()
SNAPSHOT = ROOT / "data" / "spend_lens_snapshot.csv"
SNAPSHOT_COLUMNS = ["ref", "name", "kind", "vendor", "owned_in_build1", "month", "usage_usd", "usd_to_nzd"]


def _has_owner(entry: dict) -> bool:
    """Build 1's rule: a key belongs to a person, or names an owner."""
    return any(isinstance(entry.get(k), str) and entry[k].strip() for k in ("person", "owner"))


def _openai_cost_by_key(files: list[str]) -> dict[str, float]:
    out = defaultdict(float)
    for f in files:
        for bucket in json.loads(Path(f).read_text())["data"]:
            for r in bucket["results"]:
                if r.get("api_key_id"):
                    out[r["api_key_id"]] += float(r["amount"]["value"])
    return out


def _anthropic_cost_by_key(usage_files: list[str], cost_files: list[str]) -> dict[str, float]:
    """Cost is reported by workspace, not key. As build 1 does, share each day's cost for a
    workspace and token type across keys by the tokens of that type they used that day."""
    tokens = defaultdict(lambda: defaultdict(float))   # (day, workspace, token type) -> key -> tokens
    for f in usage_files:
        for bucket in json.loads(Path(f).read_text())["data"]:
            day = str(bucket["starting_at"])[:10]
            for r in bucket["results"]:
                cc = r.get("cache_creation") or {}
                values = {"uncached_input_tokens": r.get("uncached_input_tokens", 0),
                          "cache_read_input_tokens": r.get("cache_read_input_tokens", 0),
                          "output_tokens": r.get("output_tokens", 0)}
                values.update({f"cache_creation.{k}": v for k, v in cc.items()})
                for t, v in values.items():
                    if v:
                        tokens[(day, r.get("workspace_id"), t)][r.get("api_key_id")] += v
    out = defaultdict(float)
    for f in cost_files:
        for bucket in json.loads(Path(f).read_text())["data"]:
            day = str(bucket["starting_at"])[:10]
            for r in bucket["results"]:
                usd = float(r["amount"]) / 100   # amount is in cents
                by_key = tokens.get((day, r.get("workspace_id"), r.get("token_type")))
                if not by_key:   # no matching tokens: share by all tokens in that workspace and day
                    by_key = defaultdict(float)
                    for (d, ws, _), keys in tokens.items():
                        if d == day and ws == r.get("workspace_id"):
                            for k, v in keys.items():
                                by_key[k] += v
                total = sum(by_key.values())
                for key, n in by_key.items():
                    out[key] += usd * n / total if total else 0.0
    return out


def read_build1(build1: Path = BUILD1) -> list[dict]:
    """Spend lines from build 1's demo settings and exports, for the last month of its period."""
    settings = yaml.safe_load((build1 / "demo" / "config" / "settings.yaml").read_text())
    exports = build1 / "output" / "demo" / "exports"
    month = str(settings["period"]["end"])[:7]
    fx = float(settings["currency"]["usd_to_nzd"])
    inputs = settings["inputs"]

    keys = list(settings.get("api_keys") or [])
    if inputs.get("api_keys_file") and (exports / inputs["api_keys_file"]).exists():
        keys += json.loads((exports / inputs["api_keys_file"]).read_text())

    def files(pattern):
        return sorted(f for f in glob.glob(str(exports / pattern)) if month in Path(f).name)

    costs = dict(_openai_cost_by_key(files(inputs["openai"]["costs"])))
    costs.update(_anthropic_cost_by_key(files(inputs["anthropic"]["usage"]), files(inputs["anthropic"]["cost"])))

    lines = [{"ref": k["key_id"], "name": k["name"], "kind": "API key", "vendor": k["vendor"],
              "owned_in_build1": "Yes" if _has_owner(k) else "No", "month": month,
              "usage_usd": round(costs.get(k["key_id"], 0.0), 2), "usd_to_nzd": fx} for k in keys]

    seat_tools = [inputs["m365_copilot"]["tool"]]
    for m in sorted((build1 / "demo" / "config" / "mappers").glob("*.yaml")):
        spec = yaml.safe_load(m.read_text())
        if spec.get("seat"):
            seat_tools.append(spec["tool"])
    lines += [{"ref": t, "name": t, "kind": "Seat tool", "vendor": "", "owned_in_build1": "Not tracked",
               "month": month, "usage_usd": "", "usd_to_nzd": fx} for t in seat_tools]
    return lines


def build1_unowned_figure(build1: Path = BUILD1) -> str | None:
    """The unowned spend figure printed on build 1's own dashboard, as a cross-check."""
    page = build1 / "output" / "demo" / "dashboard.html"
    if not page.exists():
        return None
    m = re.search(r"no named owner \(NZ\$([\d,]+)\)", page.read_text())
    return m.group(1) if m else None


def load_lines(build1: Path = BUILD1, save_snapshot: bool = True) -> tuple[list[dict], str]:
    if (build1 / "demo" / "config" / "settings.yaml").exists():
        lines = read_build1(build1)
        if save_snapshot:
            with open(SNAPSHOT, "w", newline="") as f:
                w = csv.DictWriter(f, SNAPSHOT_COLUMNS)
                w.writeheader()
                w.writerows(lines)
        return lines, "build 1 demo data (ai-spend-lens, read only)"
    if SNAPSHOT.exists():
        with open(SNAPSHOT, newline="") as f:
            return list(csv.DictReader(f)), "saved snapshot data/spend_lens_snapshot.csv (build 1 not found)"
    raise FileNotFoundError(f"Build 1 not found at {build1} and no snapshot at {SNAPSHOT}")


@dataclass
class SpendLink:
    month: str
    fx: float
    before_nzd: float
    after_nzd: float
    unowned: list[dict] = field(default_factory=list)   # build 1 lines with no owner, plus their match
    matched_lines: int = 0
    total_lines: int = 0
    source: str = ""
    build1_figure: str | None = None


def link(register: list[dict], lines: list[dict], source: str = "", build1_figure: str | None = None) -> SpendLink:
    by_ref = {e["spend_lens_ref"]: e for e in register if e.get("spend_lens_ref")}
    fx = float(lines[0]["usd_to_nzd"])
    month = lines[0]["month"]
    unowned, before, after = [], 0.0, 0.0
    for line in lines:
        entry = by_ref.get(line["ref"])
        if line["owned_in_build1"] == "No":
            nzd = float(line["usage_usd"] or 0) * fx
            owned_now = bool(entry and (entry.get("business_owner") or "").strip())
            before += nzd
            after += 0.0 if owned_now else nzd
            unowned.append({"name": line["name"], "nzd": nzd, "register_id": entry["id"] if entry else "",
                            "owner_team": entry["owner_team"] if entry else "", "owned_now": owned_now})
    matched = sum(1 for line in lines if line["ref"] in by_ref)
    return SpendLink(month, fx, round(before, 2), round(after, 2), unowned, matched, len(lines), source, build1_figure)


def run(register: list[dict], build1: Path = BUILD1) -> SpendLink:
    lines, source = load_lines(build1)
    return link(register, lines, source, build1_unowned_figure(build1))
