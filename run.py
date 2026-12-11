"""Build every output from the data in one go:  python run.py

Fictional company. Synthetic data.
"""

import shutil
import sys

from register import LABEL, ROOT, board_pdf, csv_outputs, dashboard, guides, load, spend_link, summary

OUTPUT = ROOT / "output"
DOCS = ROOT / "docs"
FILES = ["dashboard.html", "board_summary.pdf", "register_actions.csv", "intake_results.csv"]


def main() -> int:
    q = load.questions()
    register = load.register()
    link = spend_link.run(register)
    s = summary.build(register, link, load.read_csv(load.NEW_REQUESTS))

    OUTPUT.mkdir(exist_ok=True)
    (OUTPUT / "dashboard.html").write_text(dashboard.render(s))
    board_pdf.render(s, OUTPUT / "board_summary.pdf")
    csv_outputs.register_actions(s, OUTPUT / "register_actions.csv")
    csv_outputs.intake_results(s, OUTPUT / "intake_results.csv")
    DOCS.mkdir(exist_ok=True)
    for f in FILES:
        shutil.copyfile(OUTPUT / f, DOCS / f)
    written = guides.write_all(q)

    L = s.link
    print(LABEL)
    print(f"Register: {len(s.register)} tools as at {s.as_at}. "
          f"High {s.tier_counts['High']}, Medium {s.tier_counts['Medium']}, Low {s.tier_counts['Low']}.")
    print(f"Unowned AI spend: NZ${L.before_nzd:,.0f} a month before the register, NZ${L.after_nzd:,.0f} after.")
    print(f"  from {L.source}; {L.month}; build 1 dashboard shows NZ${L.build1_figure or 'n/a'}")
    print(f"{len(s.no_invoice)} AI tools in use that no invoice would show.")
    print(f"Overdue reviews: {len(s.overdue)}. Approvals pending: {len(s.pending)}.")
    for r in s.intake:
        print(f"  {r['request_id']} {r['tool_name']}: {r['tier']}, duplicate {r['duplicate_flag']}"
              + (f" ({r['duplicate_of']})" if r["duplicate_of"] else ""))
    print(f"Wrote {', '.join(FILES)} to output/ and docs/, and {len(written)} guides to guides/.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
