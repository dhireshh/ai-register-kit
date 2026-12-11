"""Write the setup guides from intake/questions.yaml, so they always match the form."""

from pathlib import Path

from register import LABEL, ROOT
from register.tiering import REVIEW_MONTHS, ROUTES

GUIDES = ROOT / "guides"
PI_LINK = "../docs/personal-information.md"

SP_TYPE = {"text": "Single line of text", "long_text": "Multiple lines of text", "choice": "Choice",
           "number": "Number"}
FORMS_TYPE = {"text": "Text", "long_text": "Text, with Long answer switched on", "choice": "Choice",
              "number": "Text, with the Number restriction"}
JIRA_TYPE = {"text": "Short text", "long_text": "Paragraph", "choice": "Dropdown", "number": "Number"}

# Register columns that are not intake questions: the flow fills these in.
EXTRA_COLUMNS = [
    ("Risk tier", "Choice", "High, Medium, Low"),
    ("Approval status", "Choice", "Pending, Approved, Rejected"),
    ("Approved on", "Date and time", "Date only"),
    ("Next review", "Date and time", "Date only"),
]

TIER_RULES = """- **High**: the sensitive list answer is Yes or Not sure, OR decisions about people is Yes, OR all three of:
  personal information is Yes or Not sure, data location is not New Zealand, and vendor training is Yes or Not sure.
- **Medium**: not High, and personal information is Yes or Not sure, OR customers see the output.
- **Low**: everything else."""


def _header(title: str, q: dict) -> list[str]:
    return [f"# {title}", "", f"*{LABEL}* Generated from `intake/questions.yaml` by `python run.py`. "
            "Do not edit by hand; change the questions file and run it again.", "",
            f"What counts as personal information: [Ashby's personal information page]({PI_LINK}).", ""]


def _question_table(q: dict, type_map: dict, type_header: str) -> list[str]:
    lines = [f"| # | Question | {type_header} | Required | Options | Register column |", "|---|---|---|---|---|---|"]
    for i, x in enumerate(q["questions"], 1):
        opts = ", ".join(x.get("options", [])) or "-"
        lines.append(f"| {i} | {x['text']} | {type_map[x['type']]} | {'Yes' if x.get('required') else 'No'} | {opts} "
                     f"| {x['column']} |")
    return lines


def _help_lines(q: dict) -> list[str]:
    out = ["Help text to paste under each question (as the question subtitle):", ""]
    for i, x in enumerate(q["questions"], 1):
        if x.get("help"):
            out.append(f"{i}. {x['text']}  \n   {' '.join(str(x['help']).split())}")
    return out


def m365(q: dict) -> str:
    n = len(q["questions"])
    L = _header("Build the AI tool intake in Microsoft Forms and Power Automate", q)
    L += ["This builds the same intake as the demo: a Microsoft Form for requests, a Power Automate flow that works out",
          "the risk tier and sends each request to the right approver, and a SharePoint list that is the register.",
          "You need a Microsoft 365 work account with Forms, Power Automate and a SharePoint site. The Forms trigger",
          "and action names were checked against Microsoft Learn in December 2026. Other button names are from the",
          "current Microsoft 365 screens as best known and are not checked against a live tenant; Microsoft moves",
          "buttons often, so if a label differs slightly, look for the nearest match.", "",
          "## Part 1: the SharePoint list (the register)", "",
          "Where: in your browser, on the SharePoint site your finance or operations team uses.", "",
          "1. Select **+ New**, then **List**, then **Blank list**. Name it `AI register` and select **Create**.",
          "2. The list starts with a **Title** column. Rename it: select the **Title** column heading, then",
          "   **Column settings**, then **Edit**, and change the name to `Tool name`. Select **Save**.",
          "3. For each row below (skip the first, which is now `Tool name`), select **+ Add column**, choose the type,",
          "   select **Next**, type the name, add the choices where listed, and select **Save**.", "",
          "| Column name | Type | Choices |", "|---|---|---|"]
    for x in q["questions"][1:]:
        L.append(f"| {x['column']} | {SP_TYPE[x['type']]} | {', '.join(x.get('options', [])) or '-'} |")
    for name, typ, choices in EXTRA_COLUMNS:
        L.append(f"| {name} | {typ} | {choices} |")
    L += ["", "4. Create a second blank list named `AI approvers` with two columns: `Role` (Single line of text) and",
          "   `Email` (Single line of text). Add one row each for: each team manager (role `Team manager: <team name>`),",
          "   `Finance manager`, `Privacy officer` and `Leadership team` (a shared mailbox or the CEO's address).", "",
          "## Part 2: the form", "",
          "Where: in your browser at forms.office.com, signed in with your work account.", "",
          f"1. Select **New Form**. Title: `{q['form_title']}`.",
          f"2. Select the description box under the title and paste: {' '.join(q['form_intro'].split())}",
          "   Add the link to the personal information page after it.",
          f"3. Add the {n} questions below in order. For each one select **+ Add new** (or **Add new question**), pick",
          "   the type, type the question, and switch on **Required**. For a choice question, type each option.", "",
          *_question_table(q, FORMS_TYPE, "Forms question type"), "",
          "4. For the cost question: select the **...** (More settings for this question) on the question, choose",
          "   **Restrictions**, then **Number**.",
          "5. For each question with help text: select **...** on the question, choose **Add subtitle**, and paste",
          "   the help text below.",
          "6. Select **...** (top right), then **Settings**. Choose **Only people in my organisation can respond**.",
          "7. Select **Collect responses** and copy the link to share with staff.", "",
          *_help_lines(q), "",
          "## Part 3: the flow (tier, approval, register)", "",
          "Where: in your browser at make.powerautomate.com, signed in with the same work account.", "",
          "1. Select **+ Create**, then **Automated cloud flow**. Name it `AI tool intake`. In the trigger search, type",
          "   `Forms`, pick **When a new response is submitted**, and select **Create**.",
          "2. In the trigger, choose your form from the **Form Id** list.",
          "3. Select **+** under the trigger, then **Add an action**. Search `Forms` and add **Get response details**.",
          "   Set **Form Id** to your form and **Response Id** to the **Response Id** from the trigger (dynamic content).",
          "4. Add the action **Initialize variable**: Name `Tier`, Type **String**, Value `Low`.",
          "5. Work out the tier with two **Condition** actions. Use **Add** then **Add group** to build the OR and AND",
          "   parts. The rules are:", "", TIER_RULES, "",
          "   - Condition 1 (Medium): if personal information is equal to `Yes` OR `Not sure`, OR who sees the output is",
          "     equal to `Customers or the public`: in the **True** branch add **Set variable**, `Tier` = `Medium`.",
          "   - Condition 2 (High), after Condition 1: if the sensitive list answer is `Yes` OR `Not sure`, OR decisions",
          "     about people is `Yes`, OR a group where personal information is `Yes` or `Not sure` AND data location is",
          "     not equal to `New Zealand` AND vendor training is `Yes` or `Not sure`: in the **True** branch add",
          "     **Set variable**, `Tier` = `High`.",
          "6. Add **Get items** (SharePoint): Site Address = your site, List Name = `AI approvers`. You will pick",
          "   approver emails from it with **Filter array** on `Role`.",
          "7. Add a **Switch** action on the `Tier` variable, with three cases:", ""]
    for tier in ("Low", "Medium", "High"):
        L.append(f"   - **{tier}**: {ROUTES[tier]} Review every {REVIEW_MONTHS[tier]} months (Assumption).")
    L += ["",
          "   In each case add **Start and wait for an approval** (Approvals). Approval type: **Approve/Reject - First to",
          "   respond**. Title: `AI tool request: ` plus the tool name. In **Details**, add the answers from **Get response",
          "   details** and the tier. Assigned to:",
          "   - Low: the team manager for the owner team.",
          "   - Medium: the finance manager, then a second **Start and wait for an approval** for the privacy officer.",
          "   - High: the privacy officer first; then, only if the outcome is `Approve`, the leadership team.",
          "8. After the Switch, add a **Condition**: every approval's **Outcome** is equal to `Approve`.",
          "9. In the **True** branch, add **Create item** (SharePoint): Site Address = your site, List Name =",
          "   `AI register`. Fill each column from **Get response details**. Set `Risk tier` to the `Tier` variable,",
          "   `Approval status` to `Approved`, `Approved on` to the expression `utcNow()`, and `Next review` to the",
          "   expression `addToTime(utcNow(), 12, 'Month')` for Low, `6` for Medium or `3` for High.",
          "10. In the **False** branch, add **Send an email (V2)** (Office 365 Outlook) to the person who submitted the",
          "    form, saying the request was not approved and who to talk to.",
          "11. Select **Save**, then **Test**, choose **Manually**, and submit a test response to the form.", "",
          "## Part 4: keep reviews on time", "",
          "Add a second flow: **+ Create**, **Scheduled cloud flow**, run every week. Add **Get items** on `AI register`",
          "with the filter query `NextReview le '@{utcNow()}'` (use the column's internal name), then **Apply to each**",
          "with **Send an email (V2)** to the business owner. This is what makes the 'overdue reviews' list empty.", "",
          "## Check it matches the demo", "",
          "Submit the three sample requests in `data/new_requests.csv`. The flow should give NR-01 Low, NR-02 High and",
          "NR-03 Medium. The duplicate check is not in this flow: before approving, the approver searches the register",
          "for the same vendor or a similar purpose (NR-03 matches AR-08, the product description writer).", "",
          "Sources: [Microsoft Learn, Overview of flows with Microsoft Forms](https://learn.microsoft.com/en-nz/power-automate/forms/overview);",
          "[Microsoft Learn, Common ways to use a form in a flow](https://learn.microsoft.com/en-us/power-automate/forms/popular-scenarios).", ""]
    return "\n".join(L)


def jira(q: dict) -> str:
    L = _header("Build the AI tool intake in Jira Service Management", q)
    L += ["This sets up the same intake as a Jira Service Management request type with a form, an automation rule",
          "that sets the risk tier and approvers, and an approval step in the workflow. Guide only: it has not been",
          "built in a live Jira site. You need Jira Service Management Cloud and project admin rights. Atlassian now",
          "says **work item** where older screens say **issue**; if a label differs slightly, look for the nearest match.", "",
          "## Part 1: fields for the register", "",
          "Where: in your browser, in Jira, under **Settings** (the cog, top right), then **Work items** (or **Issues**),",
          "then **Custom fields**.", "",
          "Create these custom fields, so automation and filters can read the answers:", "",
          "| Field | Type | Options |", "|---|---|---|"]
    jira_field = {"text": "Short text (plain text only)", "long_text": "Paragraph (supports rich text)",
                  "number": "Number Field", "choice": "Select List (single choice)"}
    for x in q["questions"]:
        if x["id"] == "tool_name":
            L.append(f"| {x['column']} | Use the built-in **Summary** field | - |")
            continue
        t = "User Picker (single user)" if x["id"] == "business_owner" else jira_field[x["type"]]
        L.append(f"| {x['column']} | {t} | {', '.join(x.get('options', [])) or '-'} |")
    L += ["| Risk tier | Select List (single choice) | High, Medium, Low |",
          "| Next review | Date Picker | - |", "",
          "Add the fields to the screens your service project uses.", "",
          "## Part 2: the form and request type", "",
          "Where: in your service project, **Project settings**.", "",
          "1. Select **Request types**, then **Create request type**. Name: `New AI tool request`. Pick a work type such as",
          "   **Service request with approvals**, which comes with an approval status in its workflow. Select **Create**.",
          "2. Select **Forms** in Project settings, then **Create form**. Name it",
          f"   `{q['form_title']}`. Add a **Paragraph** of intro text: {' '.join(q['form_intro'].split())}",
          "   Add the link to the personal information page.",
          "3. Add these questions in order. For each, pick the field type, type the label, tick **Required**, and for",
          "   choice questions type each option. In the question's settings, set **Linked field** to the matching",
          "   custom field from Part 1 (the Register column below), so the answer is copied onto the request.", "",
          *_question_table(q, JIRA_TYPE, "Form field type"), "",
          *_help_lines(q), "",
          "4. Select **Save changes**. Go back to **Request types**, open `New AI tool request`, and add the form on the",
          "   request form tab (Atlassian's help page: 'Add a form to the portal form for a request type'). Save.", "",
          "## Part 3: set the tier and approvers with automation", "",
          "Where: **Project settings**, then **Automation**, then **Create rule**.", "",
          "1. Trigger: **Work item created**. Add a condition: request type equals `New AI tool request`.",
          "2. Add an **IF / ELSE** block in this order, so the first match wins:", "", TIER_RULES, "",
          "   - IF the High rule matches: **Edit work item fields**, Risk tier = High, Approvers = the privacy officer.",
          "   - ELSE IF the Medium rule matches: Risk tier = Medium, Approvers = the finance manager and the privacy officer.",
          "   - ELSE: Risk tier = Low, Approvers = the manager of the owner team (keep a lookup table in the rule,",
          "     or one IF branch per team).",
          "3. Name the rule `AI intake: set tier and approvers` and select **Turn on rule**.", "",
          "## Part 4: the approval step", "",
          "Where: **Project settings**, then **Workflows**, then edit the workflow for the work type you picked.", "",
          "1. Select the **Waiting for approval** status and turn on its approval. Approvers come from the",
          "   **Approvers** field. Choose how many must approve: **all** for Medium (finance manager and privacy",
          "   officer), one for Low.",
          "2. For High, add a second approval status `Waiting for leadership` after `Waiting for approval`. When the",
          "   privacy officer approves, an automation rule (trigger **Work item transitioned**) sets Approvers to the",
          "   leadership team and moves the request into `Waiting for leadership`.",
          "3. When the final approval is given, a rule sets **Next review** to today plus "
          f"{REVIEW_MONTHS['Low']}, {REVIEW_MONTHS['Medium']} or {REVIEW_MONTHS['High']} months (Low, Medium, High; "
          "Assumption) with the smart value `{{now.plusMonths(3)}}`.",
          "4. Publish the workflow.", "",
          "## Part 5: the register view", "",
          "Save a filter or queue: request type = `New AI tool request` AND status = Approved, with the columns",
          "Tool name, Owner team, Risk tier and Next review. A second queue with `\"Next review\" <= now()` lists",
          "overdue reviews.", "",
          "## Check it matches the demo", "",
          "Raise the three requests in `data/new_requests.csv` from the portal. NR-01 should get Low, NR-02 High and",
          "NR-03 Medium. For duplicates, the approver searches the register queue for the same vendor or purpose before",
          "approving (NR-03 matches AR-08, the product description writer).", "",
          "Sources: [Atlassian, Add a form to the portal form for a request type](https://support.atlassian.com/jira-service-management-cloud/docs/add-a-form-to-the-portal-form-for-a-request-type);",
          "[Atlassian, What are forms?](https://support.atlassian.com/jira-service-management-cloud/docs/what-are-forms/).", ""]
    return "\n".join(L)


MBIE = "https://www.mbie.govt.nz/business-and-employment/business/support-for-business/responsible-ai-guidance-for-businesses"
MBIE_PDF = "https://www.mbie.govt.nz/assets/responsible-ai-guidance-for-businesses.pdf"
EU_SOURCE = "https://www.addleshawgoddard.com/en/insights/insights-briefings/2026/technology/eu-ai-act-ai-omnibus-formally-adopted/"
EU_COMMISSION = "https://digital-strategy.ec.europa.eu/en/policies/regulatory-framework-ai"
NZ_PUBLIC = "https://www.digital.govt.nz/standards-and-guidance/technology-and-architecture/artificial-intelligence/responsible-ai-guidance-for-the-public-service-genai"
NIST = "https://www.nist.gov/itl/ai-risk-management-framework"

# (register field or kit step, what it does, MBIE section (printed page), ISO/IEC 42001 Annex A control)
MAPPING = [
    ("The register as a whole", "One list of every AI tool in use",
     "Recordkeeping (p13); Appendix Two, Recordkeeping checklist: \"Each AI system should have an organisation-wide inventory\" (p38)",
     "A.4.2 Resource documentation"),
    ("Tool name, Vendor", "Identifies the tool and supplier",
     "Supporting capabilities: Procurement (p14); Appendix Two, AI Procurement checklist (p37)",
     "A.10.3 Suppliers; A.4.4 Tooling resources"),
    ("Purpose", "Says what the tool is for",
     "Understanding your 'why' for AI (p7); Recordkeeping checklist: purpose and intended use cases (p38)",
     "A.9.4 Intended use of the AI system"),
    ("Owner team, Business owner", "Names who answers for the tool",
     "Governance and accountability: Assembling a team (p8); Recordkeeping checklist: accountabilities and roles (p38)",
     "A.3.2 AI roles and responsibilities; A.10.2 Allocating responsibilities"),
    ("Cost per month", "Links the tool to spend",
     "AI Procurement checklist: cost analysis (p37)",
     "No direct control. Closest: A.10.3 Suppliers"),
    ("Data that goes in", "Records what data the tool uses",
     "Privacy (p16): classify data so you know what is personal information; Data & Modelling: Fit-for-purpose data (p20)",
     "A.4.3 Data resources"),
    ("Personal information, Sensitive list", "Flags privacy risk; sensitive data makes a tool High",
     "Compliance and legal obligations: Privacy Act 2020 (p9); Privacy (p16)",
     "A.5.4 Assessing AI system impact on individuals or groups of individuals"),
    ("Who sees the output", "Customer-facing tools go to at least Medium",
     "Stakeholder interactions: Transparency (p18); Appendix Two, AI transparency for deployers (p38)",
     "A.8.2 System documentation and information for users"),
    ("Decisions about people", "Makes a tool High; needs a human check",
     "Use & Outputs: Human-in-the-loop decision-making (p29)",
     "A.5.4 Assessing AI system impact on individuals or groups of individuals; A.9.2 Processes for responsible use of AI systems"),
    ("Where the vendor stores data", "Flags offshore data",
     "IT and Cybersecurity: jurisdictional risk (p14); AI Procurement checklist: where data is stored (p37)",
     "A.10.3 Suppliers"),
    ("Vendor trains on customer data", "Flags data reuse by the vendor",
     "AI Procurement checklist: supplier terms of service, data governance (p37); Data & Modelling: Legal and ethical data (p22)",
     "A.10.3 Suppliers"),
    ("Risk tier (tiering.py)", "Sorts tools into High, Medium, Low from the answers",
     "Risk management (p11); the guidance's proportionate risk-based approach (About, p3)",
     "A.5.2 AI system impact assessment process; A.5.3 Documentation of AI system impact assessments"),
    ("Approval route by tier", "Sends each request to the right approver",
     "Assembling a team (p8); Procurement (p14)",
     "A.3.2 AI roles and responsibilities; A.9.2 Processes for responsible use of AI systems"),
    ("Review interval, next review, overdue list", "Keeps each tool's check current",
     "Risk management: regularly update the risk inventory (p13); Recordkeeping checklist: dates of review (p39)",
     "A.6.2.6 AI system operation and monitoring"),
    ("Duplicate check (duplicates.py)", "Stops a second tool for the same job",
     "Procurement: be clear on business needs (p14); Risk management: dependencies on the tools you invest in (p13)",
     "No direct control. Closest: A.4.4 Tooling resources"),
    ("Personal information page", "Tells staff what counts as personal",
     "Privacy (p16)",
     "A.2.3 Alignment with other organisational policies"),
    ("Link to build 1 (unowned spend)", "Gives every AI cost line an owner",
     "Assembling a team: \"clearly document who is in charge of what\" (p8)",
     "A.3.2 AI roles and responsibilities"),
    ("Free and built-in tools count", "Finds AI that no invoice shows",
     "Recordkeeping: \"refer to where AI is being used and how\" (p13)",
     "A.4.2 Resource documentation"),
]


def framework() -> str:
    L = ["# Framework mapping", "",
         f"*{LABEL}* Generated by `python run.py`.", "",
         "Which part of MBIE's [Responsible AI Guidance for Businesses (July 2025)](" + MBIE + ") and which",
         "ISO/IEC 42001:2023 Annex A control each register field or kit step supports.", "",
         "| Register field or kit step | What it does | MBIE guidance section (page) | ISO/IEC 42001 control |",
         "|---|---|---|---|"]
    L += [f"| {a} | {b} | {c} | {d} |" for a, b, c, d in MAPPING]
    L += ["",
          "**How these were checked.** MBIE section names and page numbers are the printed page numbers in the July",
          f"2025 PDF ([MBIE PDF]({MBIE_PDF})), checked against its contents page and text in December 2026. The ISO/IEC",
          "42001 control numbers and titles could not be checked against the standard itself, which is sold by ISO and",
          "not free to read. They match a public summary of Annex A (ISMS.online). Check them against your own copy",
          "of the standard before relying on them for certification work.", "",
          "**Public sector clients.** The equivalent reference is the Government Chief Digital Officer's",
          f"[Responsible AI Guidance for the Public Service: GenAI]({NZ_PUBLIC}).", "",
          f"**Alternative.** Some clients use the US [NIST AI Risk Management Framework (AI RMF 1.0)]({NIST}) instead.", "",
          "## What about the EU AI Act?", "",
          "It applies to a New Zealand business only if it places AI on the EU market or the AI's output is used in the",
          "EU. Ashby does neither. The AI Omnibus (formally adopted 2026) moved the high-risk rules to 2 December 2027",
          "for standalone systems and 2 August 2028 for AI built into products. If Ashby starts selling into Europe,",
          "the register's risk tiers are the starting point.", "",
          f"Source: [Addleshaw Goddard, EU AI Act: AI Omnibus formally adopted]({EU_SOURCE}). Dates checked in December",
          f"2026 against that source and the [European Commission's AI Act page]({EU_COMMISSION}); both give the same dates.", ""]
    return "\n".join(L)


def write_all(q: dict, folder: Path = GUIDES) -> list[Path]:
    folder.mkdir(exist_ok=True)
    out = []
    for name, text in (("m365-forms-power-automate.md", m365(q)), ("jira.md", jira(q)),
                       ("framework-mapping.md", framework())):
        p = folder / name
        p.write_text(text)
        out.append(p)
    return out
