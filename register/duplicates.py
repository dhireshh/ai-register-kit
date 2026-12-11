"""Duplicate check: does a new request closely match a tool already in the register?

A request is flagged when any of these match an existing entry:
  tool name   the names are near-identical, or one contains the other
  vendor      the same vendor (an existing contract may already cover it)
  purpose     the two purposes share most of their key words

The thresholds below are judgement calls (Assumption), tuned on the demo data.
"""

import re
from dataclasses import dataclass, field
from difflib import SequenceMatcher

NAME_SIMILARITY = 0.85   # Assumption
PURPOSE_OVERLAP = 0.5    # Assumption: share of key words in common (Jaccard)

STOPWORDS = set("""a an and the for from of to in on at by with into its it our their
staff team teams so can that this use used using uses tool tools ai feature features
free version software app helps help""".split())
VENDOR_NOISE = re.compile(r"\((fictional vendor)\)|\b(inc|ltd|limited|llc|pty|corp|corporation|nz)\b\.?")


def _words(text: str) -> list[str]:
    return re.findall(r"[a-z0-9]+", str(text or "").lower())


def _norm_name(text: str) -> str:
    return " ".join(w for w in _words(text) if w not in STOPWORDS)


def _norm_vendor(text: str) -> str:
    return " ".join(_words(VENDOR_NOISE.sub(" ", str(text or "").lower())))


def _stem(w: str) -> str:
    for suffix in ("ions", "ion", "ing", "es", "s"):
        if len(w) > len(suffix) + 3 and w.endswith(suffix):
            return w[: -len(suffix)]
    return w


def _keywords(text: str) -> set[str]:
    return {_stem(w) for w in _words(text) if w not in STOPWORDS and len(w) > 2}


def name_match(a: str, b: str) -> bool:
    a, b = _norm_name(a), _norm_name(b)
    if not a or not b:
        return False
    if a == b or (min(len(a), len(b)) >= 4 and (a in b or b in a)):
        return True
    return SequenceMatcher(None, a, b).ratio() >= NAME_SIMILARITY


def vendor_match(a: str, b: str) -> bool:
    a, b = _norm_vendor(a), _norm_vendor(b)
    return bool(a) and a == b


def purpose_overlap(a: str, b: str) -> float:
    ka, kb = _keywords(a), _keywords(b)
    if not ka or not kb:
        return 0.0
    return len(ka & kb) / len(ka | kb)


@dataclass
class DuplicateResult:
    flagged: bool
    matches: list[str] = field(default_factory=list)   # register ids
    reasons: list[str] = field(default_factory=list)


def check(request: dict, register: list[dict]) -> DuplicateResult:
    found = []
    for entry in register:
        why, score = [], 0
        if name_match(request.get("tool_name"), entry.get("tool_name")):
            why.append("same or similar tool name")
            score += 2
        overlap = purpose_overlap(request.get("purpose"), entry.get("purpose"))
        if overlap >= PURPOSE_OVERLAP:
            why.append(f"similar purpose ({overlap:.0%} of key words shared)")
            score += 2
        if vendor_match(request.get("vendor"), entry.get("vendor")):
            why.append("same vendor")
            score += 1
        if why:
            found.append((score, entry, why))
    # Strongest matches first: a name or purpose match outranks a vendor-only match.
    found.sort(key=lambda f: -f[0])
    return DuplicateResult(bool(found), [e["id"] for _, e, _ in found],
                           [f"{e['id']} {e['tool_name']}: {', '.join(w)}" for _, e, w in found])
