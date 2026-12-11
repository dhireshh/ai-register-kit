"""board_summary.pdf: one page for a CFO. Teams only, never people."""

from pathlib import Path
from xml.sax.saxutils import escape

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

from register import COMPANY, LABEL
from register.summary import Summary, gaps_line, month_name, nice_date, nzd

TIER_COLOUR = {"High": colors.HexColor("#b42318"), "Medium": colors.HexColor("#8a5300"), "Low": colors.HexColor("#1e6b3a")}


def recommended_action(s: Summary) -> str:
    high_pending = [x for x in s.pending if x["tier"] == "High"]
    parts = []
    if high_pending:
        names = " and ".join(x["tool_name"] for x in high_pending)
        parts.append(f"Get the {len(high_pending)} High-risk tools in use without approval ({names}) checked by "
                     f"the privacy officer and decided by the leadership team this month")
    if s.overdue:
        w = s.overdue[0]
        parts.append(f"clear the {len(s.overdue)} overdue reviews, starting with the {w['tool_name']} "
                     f"({w['tier']} risk, {w['days_overdue']} days overdue)")
    if not parts:
        return "Keep the register reviews on schedule."
    text = ", and ".join(parts)
    return text[0].upper() + text[1:] + ". Report back at the next board meeting."


def render(s: Summary, path: Path) -> None:
    L = s.link
    ss = getSampleStyleSheet()
    body = ParagraphStyle("b", parent=ss["BodyText"], fontSize=9.5, leading=12.5, spaceAfter=3)
    small = ParagraphStyle("s", parent=body, fontSize=8, leading=10, textColor=colors.HexColor("#5b6470"))
    h1 = ParagraphStyle("h1", parent=ss["Heading1"], fontSize=17, spaceAfter=2, spaceBefore=0)
    h2 = ParagraphStyle("h2", parent=ss["Heading2"], fontSize=11.5, spaceBefore=8, spaceAfter=3)
    label = ParagraphStyle("l", parent=body, textColor=colors.HexColor("#8a5300"), fontName="Helvetica-Bold")
    big = ParagraphStyle("big", parent=body, fontSize=14, leading=17, fontName="Helvetica-Bold")
    cell = ParagraphStyle("c", parent=body, fontSize=8.5, leading=10.5, spaceAfter=0)

    unowned_names = ", ".join(u["name"].lower() for u in L.unowned)
    pi = sum(1 for x in s.no_invoice if x["personal_info"] in ("Yes", "Not sure"))
    high_inv = sum(1 for x in s.no_invoice if x["tier"] == "High")
    story = [
        Paragraph(LABEL, label),
        Paragraph(f"AI register: board summary, {COMPANY}", h1),
        Paragraph(f"As at {nice_date(s.as_at)}. {len(s.register)} AI tools in the register. NZ dollars a month. "
                  f"Teams only; named owners are in the admin file.", small),
        Paragraph("Finding 1: unowned AI spend is closed", h2),
        Paragraph(f"Unowned AI spend: {nzd(L.before_nzd)} a month before the register, {nzd(L.after_nzd)} after.", big),
        Paragraph(f"Build 1 (the AI spend lens) found {nzd(L.before_nzd)} of {month_name(L.month)} AI spend with no named owner: "
                  f"the {escape(unowned_names)}. The register now names a business owner for it in the "
                  f"{escape(', '.join(u['owner_team'] for u in L.unowned if u['owned_now']))} team. "
                  f"{L.matched_lines} of build 1's {L.total_lines} spend lines match a register entry.", body),
        Paragraph(f"<b>{escape(gaps_line(s))}</b>", body),
        Paragraph("Finding 2: AI tools a spend review cannot see", h2),
        Paragraph(f"{len(s.no_invoice)} AI tools in use that no invoice would show.", big),
        Paragraph(f"These are free tools, or AI features inside software Ashby already pays for, so they cost NZ$0 "
                  f"extra and never appear on a bill. {pi} of them take in personal information and {high_inv} are "
                  f"High risk. Only an intake form and a register find them.", body),
        Paragraph("Risk tiers and reviews", h2),
    ]
    rows = [[Paragraph(f"<b>{h}</b>", cell) for h in ("Tier", "Tools", "Who approves", "Review every")]]
    for t in ("High", "Medium", "Low"):
        rows.append([Paragraph(f'<font color="{TIER_COLOUR[t].hexval()}"><b>{t}</b></font>', cell),
                     Paragraph(str(s.tier_counts[t]), cell), Paragraph(escape(s.routes[t]), cell),
                     Paragraph(f"{s.review_months[t]} months (Assumption)", cell)])
    tbl = Table(rows, colWidths=[22 * mm, 16 * mm, 95 * mm, 40 * mm])
    tbl.setStyle(TableStyle([("LINEBELOW", (0, 0), (-1, -1), 0.4, colors.HexColor("#d8dde3")),
                             ("VALIGN", (0, 0), (-1, -1), "TOP"), ("TOPPADDING", (0, 0), (-1, -1), 2),
                             ("BOTTOMPADDING", (0, 0), (-1, -1), 2)]))
    story += [tbl, Spacer(1, 6),
              Paragraph(f"{len(s.overdue)} reviews are overdue and {len(s.pending)} tools in use are waiting for "
                        f"approval:", body)]
    rows = [[Paragraph(f"<b>{h}</b>", cell) for h in ("Tool", "Owner team", "Tier", "Status")]]
    for x in s.overdue:
        rows.append([Paragraph(escape(x["tool_name"]), cell), Paragraph(escape(x["owner_team"]), cell),
                     Paragraph(x["tier"], cell),
                     Paragraph(f"Review due {nice_date(x['next_review'])}, {x['days_overdue']} days overdue", cell)])
    for x in s.pending:
        rows.append([Paragraph(escape(x["tool_name"]), cell), Paragraph(escape(x["owner_team"]), cell),
                     Paragraph(x["tier"], cell), Paragraph("In use, approval pending", cell)])
    tbl = Table(rows, colWidths=[52 * mm, 36 * mm, 20 * mm, 65 * mm])
    tbl.setStyle(TableStyle([("LINEBELOW", (0, 0), (-1, -1), 0.4, colors.HexColor("#d8dde3")),
                             ("VALIGN", (0, 0), (-1, -1), "TOP"), ("TOPPADDING", (0, 0), (-1, -1), 2),
                             ("BOTTOMPADDING", (0, 0), (-1, -1), 2)]))
    story += [tbl,
              Paragraph("Recommended action", h2),
              Paragraph(escape(recommended_action(s)), body),
              Spacer(1, 8),
              Paragraph(f"How the figures are worked out. Finding 1: the {month_name(L.month)} usage cost of build 1's spend lines "
                        f"with no owner, from its API key list and billing exports, at NZ${L.fx:.2f} per US$1 "
                        f"(build 1's illustrative rate), less the lines the register now owns. Finding 2: register "
                        f"entries with a monthly cost of NZ$0. Tier: from the intake answers; High means sensitive "
                        f"information, decisions about people, or personal information held offshore by a vendor "
                        f"that trains on it; Medium means personal information or customer-facing. "
                        f"\"Not sure\" answers count as the riskier answer (Assumption).", small),
              Paragraph(f"{LABEL} {COMPANY} is a fictional company.", small)]

    SimpleDocTemplate(str(path), pagesize=A4, leftMargin=18 * mm, rightMargin=18 * mm, topMargin=14 * mm,
                      bottomMargin=12 * mm, title=f"AI register board summary: {COMPANY}",
                      author="AI register kit").build(story)
