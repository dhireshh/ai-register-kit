"""Tests for the register data, the build 1 link and the outputs. Fictional company. Synthetic data."""

import csv
import re
import subprocess
import sys
from datetime import date

import pytest

from register import LABEL, ROOT, load, spend_link
from register.summary import build

LINES = [
    {"ref": "key_chatbot", "name": "Customer service chatbot", "owned_in_build1": "No", "usage_usd": "100",
     "usd_to_nzd": "1.7", "month": "2026-11"},
    {"ref": "key_other", "name": "Other bot", "owned_in_build1": "No", "usage_usd": "50", "usd_to_nzd": "1.7",
     "month": "2026-11"},
    {"ref": "key_owned", "name": "Owned script", "owned_in_build1": "Yes", "usage_usd": "999", "usd_to_nzd": "1.7",
     "month": "2026-11"},
]


def test_add_months_handles_month_ends():
    assert load.add_months(date(2026, 8, 31), 6) == date(2027, 2, 28)
    assert load.add_months(date(2026, 11, 15), 3) == date(2027, 2, 15)


def test_review_overdue_and_pending_status():
    base = {"personal_info": "No", "sensitive_info": "No", "output_audience": "Staff only",
            "decisions_about_people": "No", "vendor_data_location": "New Zealand", "vendor_trains": "No",
            "cost_nzd_month": "0"}
    overdue = load.enrich({**base, "approval_status": "Approved", "last_review": "2025-11-01"}, date(2026, 12, 1))
    assert overdue["status"] == "Review overdue" and overdue["days_overdue"] == 30
    ok = load.enrich({**base, "approval_status": "Approved", "last_review": "2026-06-01"}, date(2026, 12, 1))
    assert ok["status"] == "Up to date"
    pending = load.enrich({**base, "approval_status": "Pending"}, date(2026, 12, 1))
    assert pending["status"] == "Approval pending"


def test_spend_link_before_and_after():
    reg = [{"id": "AR-12", "spend_lens_ref": "key_chatbot", "business_owner": "A Person", "owner_team": "Customer service"}]
    r = spend_link.link(reg, LINES)
    assert r.before_nzd == pytest.approx(255.0)   # (100 + 50) x 1.7, owned line excluded
    assert r.after_nzd == pytest.approx(85.0)     # only the other bot is still unowned
    assert r.matched_lines == 1


def test_spend_link_entry_without_owner_does_not_close_spend():
    reg = [{"id": "AR-12", "spend_lens_ref": "key_chatbot", "business_owner": " ", "owner_team": "Customer service"}]
    assert spend_link.link(reg, LINES).after_nzd == pytest.approx(255.0)


def test_register_data_meets_the_brief():
    reg = load.register()
    assert 18 <= len(reg) <= 22
    linked = [e for e in reg if e["spend_lens_ref"]]
    free = [e for e in reg if e["no_invoice"]]
    assert 12 <= len(linked) <= 16 and 5 <= len(free) <= 7
    assert sum(1 for e in free if e["personal_info"] == "Yes") >= 2
    assert {e["tier"] for e in reg} == {"High", "Medium", "Low"}
    assert sum(1 for e in reg if e["status"] == "Review overdue") >= 2
    assert 1 <= sum(1 for e in reg if e["status"] == "Approval pending") <= 2
    assert all(e["business_owner"] and e["owner_team"] for e in reg)


def test_sample_requests_show_low_high_and_duplicate():
    s = build(load.register(), spend_link.link([], LINES), load.read_csv(load.NEW_REQUESTS))
    by_id = {r["request_id"]: r for r in s.intake}
    assert by_id["NR-01"]["tier"] == "Low" and by_id["NR-01"]["duplicate_flag"] == "No"
    assert by_id["NR-02"]["tier"] == "High" and by_id["NR-02"]["duplicate_flag"] == "No"
    assert by_id["NR-03"]["duplicate_flag"] == "Yes" and by_id["NR-03"]["duplicate_of"].startswith("AR-08")


def test_guides_cover_every_question():
    from register import guides
    q = load.questions()
    for text in (guides.m365(q), guides.jira(q)):
        for x in q["questions"]:
            assert x["text"] in text


@pytest.fixture(scope="module")
def built():
    subprocess.run([sys.executable, str(ROOT / "run.py")], check=True, capture_output=True, cwd=ROOT)
    return ROOT / "output"


def test_outputs_exist_and_are_labelled(built):
    assert LABEL in (built / "dashboard.html").read_text()
    for f in ("register_actions.csv", "intake_results.csv"):
        assert (built / f).read_text().startswith(f"# {LABEL}")
    from pypdf import PdfReader
    pdf = PdfReader(str(built / "board_summary.pdf"))
    assert len(pdf.pages) == 1 and LABEL in pdf.pages[0].extract_text()


def test_board_outputs_name_teams_not_people(built):
    names = {e["business_owner"] for e in load.register()}
    names |= {r["business_owner"] for r in load.read_csv(load.NEW_REQUESTS)}
    from pypdf import PdfReader
    texts = [(built / "dashboard.html").read_text(), (built / "intake_results.csv").read_text(),
             PdfReader(str(built / "board_summary.pdf")).pages[0].extract_text().replace("\n", " ")]
    for text in texts:
        for n in names:
            assert n not in text, n
    actions = (built / "register_actions.csv").read_text()
    assert all(n in actions for n in {e["business_owner"] for e in load.register()})


def test_no_em_dashes_anywhere(built):
    skip = {".venv", ".git", "__pycache__", ".pytest_cache"}
    for p in ROOT.rglob("*"):
        if p.is_file() and not skip & set(p.parts) and p.suffix in {".py", ".md", ".html", ".csv", ".yaml", ".txt", ""}:
            assert chr(0x2014) not in p.read_text(errors="ignore"), p


def test_docs_copies_match_output(built):
    for f in ("dashboard.html", "register_actions.csv", "intake_results.csv"):
        assert (ROOT / "docs" / f).read_text() == (built / f).read_text()


def test_gaps_line_states_open_gaps(built):
    from register.summary import gaps_line
    s = build(load.register(), spend_link.link([], LINES), [])
    line = gaps_line(s)
    assert line == "Unowned spend is closed, but 2 tools are in use without approval (both High risk) and 4 reviews are overdue."
    assert line in (built / "dashboard.html").read_text()
    from pypdf import PdfReader
    assert "2 tools are in use without approval" in PdfReader(str(built / "board_summary.pdf")).pages[0].extract_text()


def test_dashboard_footer_links_to_code_and_series(built):
    page = (built / "dashboard.html").read_text()
    footer = page[page.index("<footer"):page.index("</footer>")]
    text = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", "", footer)).replace("&middot;", "·").strip()
    assert text == ("Code for this dashboard: github.com/dhireshh/ai-register-kit · Part 2 of a series. "
                    "See all builds: github.com/dhireshh")
    assert '<a href="https://github.com/dhireshh/ai-register-kit" target="_blank" rel="noopener">' in footer
    assert '<a href="https://github.com/dhireshh" target="_blank" rel="noopener">' in footer
