"""dashboard.html: one self-contained page for a finance manager. Teams only, never people."""

from html import escape

from register import COMPANY, LABEL
from register.summary import Summary, gaps_line, month_name, nice_date, nzd

BUILD1_DASHBOARD = "https://dhireshh.github.io/ai-spend-lens/sample/dashboard.html"
BUILD1_REPO = "https://github.com/dhireshh/ai-spend-lens"
PI_PAGE = "https://github.com/dhireshh/ai-register-kit/blob/main/docs/personal-information.md"

CSS = """
:root{--ink:#1f2328;--muted:#5b6470;--line:#d8dde3;--surface:#ffffff;--page:#f5f6f8;
--high:#b42318;--high-bg:#fdecea;--med:#8a5300;--med-bg:#fff4e0;--low:#1e6b3a;--low-bg:#e8f5ec;--accent:#1d4e89}
@media (prefers-color-scheme: dark){:root{--ink:#e6e8eb;--muted:#a4adb8;--line:#39414b;--surface:#1c2128;--page:#12161b;
--high:#ff9b8f;--high-bg:#3a1d1a;--med:#f5c26b;--med-bg:#33280f;--low:#7fd49c;--low-bg:#16301f;--accent:#8db8ef}}
*{box-sizing:border-box}body{margin:0;font:15px/1.5 system-ui,-apple-system,"Segoe UI",sans-serif;color:var(--ink);background:var(--page)}
main{max-width:1100px;margin:0 auto;padding:24px 20px 48px}
h1{font-size:26px;margin:0 0 4px}h2{font-size:18px;margin:0 0 10px}p{margin:6px 0}
.label{display:inline-block;background:var(--med-bg);color:var(--med);border:1px solid var(--med);border-radius:6px;padding:2px 10px;font-weight:600;font-size:13px}
.muted{color:var(--muted)}.small{font-size:13px}
.card{background:var(--surface);border:1px solid var(--line);border-radius:10px;padding:18px 20px;margin-top:16px}
.grid{display:grid;gap:16px}.g2{grid-template-columns:repeat(auto-fit,minmax(300px,1fr))}.g3{grid-template-columns:repeat(auto-fit,minmax(200px,1fr))}
.hero{font-size:34px;font-weight:700;line-height:1.15;margin:6px 0;font-variant-numeric:tabular-nums}
.hero .arrow{color:var(--muted);font-weight:400}
.tile .n{font-size:30px;font-weight:700;font-variant-numeric:tabular-nums}
table{width:100%;border-collapse:collapse;font-size:14px}th,td{text-align:left;padding:7px 8px;border-bottom:1px solid var(--line);vertical-align:top}
th{font-size:12px;text-transform:uppercase;letter-spacing:.03em;color:var(--muted);font-weight:600}
td.num,th.num{text-align:right;font-variant-numeric:tabular-nums}
.tier{display:inline-block;border-radius:5px;padding:1px 8px;font-weight:600;font-size:13px;white-space:nowrap}
.High{color:var(--high);background:var(--high-bg)}.Medium{color:var(--med);background:var(--med-bg)}.Low{color:var(--low);background:var(--low-bg)}
.flag{font-weight:600;color:var(--high)}
a{color:var(--accent)}
.scroll{overflow-x:auto}
"""

TIER_ICON = {"High": "&#9650;", "Medium": "&#9679;", "Low": "&#9660;"}


def tier_badge(t: str) -> str:
    return f'<span class="tier {t}">{TIER_ICON[t]} {t}</span>'


def table(headers: list[str], rows: list[list[str]], num_cols: set[int] = frozenset()) -> str:
    head = "".join(f'<th class="num">{h}</th>' if i in num_cols else f"<th>{h}</th>" for i, h in enumerate(headers))
    body = "".join("<tr>" + "".join(f'<td class="num">{c}</td>' if i in num_cols else f"<td>{c}</td>"
                                    for i, c in enumerate(r)) + "</tr>" for r in rows)
    return f'<div class="scroll"><table><thead><tr>{head}</tr></thead><tbody>{body}</tbody></table></div>'


def render(s: Summary) -> str:
    L = s.link
    e = escape
    unowned_names = ", ".join(u["name"] for u in L.unowned) or "none"
    closed_by = ", ".join(f"{u['register_id']} (owner team: {u['owner_team']})" for u in L.unowned if u["owned_now"])
    check = (f" Build 1's own dashboard shows NZ${L.build1_figure}, so the two agree."
             if L.build1_figure else "")
    invisible_pi = sum(1 for x in s.no_invoice if x["personal_info"] in ("Yes", "Not sure"))
    invisible_high = sum(1 for x in s.no_invoice if x["tier"] == "High")
    month_label = month_name(L.month)

    parts = [f"""<!DOCTYPE html><html lang="en-NZ"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>AI register: {COMPANY}</title><style>{CSS}</style></head><body><main>
<p><span class="label">{LABEL}</span></p>
<h1>AI register: {COMPANY}</h1>
<p class="muted">Which AI tools the company uses, which team owns each one, how risky each is, and when it is next
reviewed. Register as at {nice_date(s.as_at)}. {len(s.register)} tools. Teams only on this page; named owners are in the
admin file. All amounts are NZ dollars a month.</p>

<div class="grid g2">
<section class="card"><h2>1. Unowned AI spend closed</h2>
<div class="hero">{nzd(L.before_nzd)} <span class="arrow">&rarr;</span> {nzd(L.after_nzd)}</div>
<p><b>Unowned AI spend: {nzd(L.before_nzd)} a month before the register, {nzd(L.after_nzd)} after.</b></p>
<p><span class="flag">{e(gaps_line(s))}</span></p>
<p class="small muted">Before: the {month_label} usage cost of the build 1 spend lines with no named owner ({e(unowned_names)}),
from build 1's API key list and billing exports, at NZ${L.fx:.2f} per US$1 (build 1's illustrative rate).{check}
After: the same lines, less those the register now gives a business owner: {e(closed_by) or "none"}.
<a href="{BUILD1_DASHBOARD}">See build 1, the AI spend lens</a>.</p></section>

<section class="card"><h2>2. AI tools no invoice would show</h2>
<div class="hero">{len(s.no_invoice)}</div>
<p><b>{len(s.no_invoice)} AI tools in use that no invoice would show.</b></p>
<p class="small muted">Register entries with a cost of NZ$0 a month: free tools, or AI features inside software Ashby already
pays for. A spend review cannot find them. {invisible_pi} of them take in personal information and {invisible_high}
are High risk.</p></section>
</div>

<section class="card"><h2>Tools by risk tier</h2>
<div class="grid g3">"""]
    for t in ("High", "Medium", "Low"):
        parts.append(f"""<div class="tile">{tier_badge(t)}<div class="n">{s.tier_counts[t]}</div>
<p class="small">{e(s.routes[t])}<br><span class="muted">Review every {s.review_months[t]} months (Assumption).</span></p></div>""")
    parts.append("</div></section>")

    rows = [[e(x["owner_team"]), e(x["tool_name"]), tier_badge(x["tier"]), nice_date(x["next_review"]),
             f'<span class="flag">{x["days_overdue"]} days overdue</span>'] for x in s.overdue]
    rows += [[e(x["owner_team"]), e(x["tool_name"]), tier_badge(x["tier"]), "Not yet approved",
              '<span class="flag">Approval pending</span>'] for x in s.pending]
    parts.append(f"""<section class="card"><h2>Overdue reviews and pending approvals</h2>
<p>{len(s.overdue)} reviews are overdue and {len(s.pending)} tools in use are still waiting for approval.</p>
{table(["Owner team", "Tool", "Tier", "Review was due", "Status"], rows)}</section>""")

    reg_rows = [[x["id"], e(x["tool_name"]), e(x["vendor"]), e(x["owner_team"]), tier_badge(x["tier"]),
                 "No invoice" if x["no_invoice"] else f"{x['cost']:,.0f}",
                 e(x["approval_status"]), nice_date(x["next_review"]) or "After approval",
                 f'<span class="flag">{x["status"]}</span>' if x["status"] != "Up to date" else x["status"]]
                for x in s.register]
    parts.append(f"""<section class="card"><h2>The register</h2>
<p class="small muted">Sorted by tier. Tier comes from the intake answers (see "How the tier is set" below). Costs for
tools that appear in build 1 are its {month_label} figures.</p>
{table(["ID", "Tool", "Vendor", "Owner team", "Tier", "NZ$ a month", "Approval", "Next review", "Status"], reg_rows, {5})}
</section>""")

    in_rows = [[x["request_id"], e(x["tool_name"]), e(x["owner_team"]), tier_badge(x["tier"]), e(x["tier_reasons"]),
                e(x["approval_route"]),
                (f'<span class="flag">Yes</span>: {e(x["duplicate_reasons"].split(" | ")[0])}'
                 + (f" (and {len(x['duplicate_of'].split(', ')) - 1} more)" if ", " in x["duplicate_of"] else ""))
                if x["duplicate_flag"] == "Yes" else "No"] for x in s.intake]
    parts.append(f"""<section class="card"><h2>How a new request comes in</h2>
<p>Staff fill in a 13-question intake form. The answers set the risk tier, the tier sets the approver, and the
duplicate check looks for a similar tool already in the register. Three sample requests:</p>
{table(["Request", "Tool", "Team", "Tier", "Why", "Approval route", "Possible duplicate"], in_rows)}</section>""")

    parts.append(f"""<section class="card"><h2>How the tier is set</h2>
<p><b>High</b>: anything from the sensitive list, or the tool makes or informs decisions about people, or personal
information is stored offshore by a vendor that trains on customer data.</p>
<p><b>Medium</b>: personal information (not sensitive), or customers see the output.</p>
<p><b>Low</b>: everything else (no personal information, staff use only).</p>
<p class="small muted">A "Not sure" answer counts as the riskier answer (Assumption). What counts as personal information:
<a href="{PI_PAGE}">Ashby's personal information page</a>.</p></section>

<section class="card"><h2>Link to build 1 and assumptions</h2>
<p>Build 1, the <a href="{BUILD1_DASHBOARD}">AI spend lens</a> (<a href="{BUILD1_REPO}">code</a>), flags AI spend with no
owner. This register supplies the owners. {L.matched_lines} of build 1's {L.total_lines} spend lines match a register
entry, by API key id or tool name.</p>
<ul class="small">
<li>Review intervals (12, 6 and 3 months) are assumptions, not rules from a source.</li>
<li>"Not sure" answers count as Yes, or as offshore for data location (Assumption).</li>
<li>Duplicate check thresholds are judgement calls (Assumption).</li>
<li>The register is judged as at {nice_date(s.as_at)}, a fixed date so the demo gives the same result each run.</li>
<li>Exchange rate NZ${L.fx:.2f} per US$1 comes from build 1, where it is illustrative, not a market rate.</li>
</ul>
<p class="small muted">Source of the build 1 figures: {e(L.source)}.</p>
</section>
<p class="small muted" style="margin-top:20px">{LABEL} {COMPANY} is a fictional company. Every person, vendor answer and
amount in the register is made up.</p>
</main>
<footer class="small muted" style="max-width:1100px;margin:0 auto;padding:12px 20px 32px;border-top:1px solid var(--line)">
Code for this dashboard: <a href="https://github.com/dhireshh/ai-register-kit" target="_blank" rel="noopener">github.com/dhireshh/ai-register-kit</a>
&middot; Part 2 of a series. See all builds: <a href="https://github.com/dhireshh" target="_blank" rel="noopener">github.com/dhireshh</a>
</footer></body></html>""")
    return "\n".join(parts)
