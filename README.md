# AI register and intake kit

*Fictional company. Synthetic data.*

Part 2 of a series of open tools on getting a return from AI spend. 
It builds on part 1, the [AI spend lens](https://github.com/dhireshh/ai-spend-lens): part 1 finds AI spend nobody owns, this kit gives every AI tool an owner.
[About the series](https://github.com/dhireshh).

[View the live dashboard](https://dhireshh.github.io/ai-register-kit/dashboard.html) · [Board summary PDF](docs/board_summary.pdf)

**What this shows.** One page where a finance manager or CFO can see which AI tools the company uses, which team owns each one, how risky each is, and when it is next reviewed. It also shows how a new AI tool request comes in, gets a risk level, and goes to the right approver.

## The two headline findings

The demo company is Ashby Garden Supplies, a fictional online garden supplies business with 200 staff. The register holds 20 AI tools as at 1 December 2026.

1. **Unowned AI spend: NZ$3,128 a month before the register, NZ$0 after.** Build 1 found November 2026 AI spend with no named owner: the customer service chatbot's API bill (US$1,840 at NZ$1.70 per US$1). The register names a business owner for it in the Customer service team, so nothing is left unowned. That does not mean the work is finished: unowned spend is closed, but 2 tools are in use without approval (both High risk) and 4 reviews are overdue.
2. **6 AI tools in use that no invoice would show.** These are free tools, or AI features inside software Ashby already pays for (accounting, design, ecommerce and HR software, a free chatbot and a free writing tool). They cost NZ$0 extra, so a spend review cannot find them. 3 of them take in personal information and 3 are High risk.

Also in the register: 6 High, 7 Medium and 7 Low risk tools; 4 reviews overdue; 2 tools in use still waiting for approval.

## What you get

| Output | For | Names people? |
|---|---|---|
| [`dashboard.html`](https://dhireshh.github.io/ai-register-kit/dashboard.html) | Finance manager, CFO | No, teams only |
| [`board_summary.pdf`](docs/board_summary.pdf) | Board: one page, the two findings, tiers, overdue reviews, one recommended action | No, teams only |
| [`register_actions.csv`](docs/register_actions.csv) | Register administrator: each owner's next action | Yes, the only file that does |
| [`intake_results.csv`](docs/intake_results.csv) | The 3 sample requests with tier, approver and duplicate check | No |

Setup guides, generated from the intake questions so they always match:

- [Microsoft Forms and Power Automate, with a SharePoint list as the register](guides/m365-forms-power-automate.md)
- [Jira Service Management form and request type with approvals](guides/jira.md)
- [Framework mapping: MBIE Responsible AI Guidance for Businesses and ISO/IEC 42001](guides/framework-mapping.md)

And the staff guide [What counts as personal information at Ashby Garden Supplies](docs/personal-information.md).

## How a request is handled

1. Staff fill in a 13-question form ([`intake/questions.yaml`](intake/questions.yaml)): tool, vendor, purpose, owner team, business owner, cost, data, personal information, sensitive information, who sees the output, decisions about people, where the vendor stores data, and whether the vendor trains on customer data.
2. The answers set the risk tier:
   - **High**: anything from the sensitive list, or the tool makes or informs decisions about people, or personal information is stored offshore by a vendor that trains on customer data.
   - **Medium**: personal information (not sensitive), or customers see the output.
   - **Low**: everything else.
3. The tier sets the approver and the review cycle:

| Tier | Who approves | Review every |
|---|---|---|
| Low | Team manager | 12 months (Assumption) |
| Medium | Finance manager approves the cost; privacy officer checks data use | 6 months (Assumption) |
| High | Privacy officer checks first; leadership team approves before purchase | 3 months (Assumption) |

4. A duplicate check flags a request whose tool name, vendor or purpose closely matches a tool already in the register. In the demo, a request for an AI product copy writer is caught because the register already has one.

## How it links to build 1

Build 1 is the [AI spend lens](https://github.com/dhireshh/ai-spend-lens) ([live dashboard](https://dhireshh.github.io/ai-spend-lens/sample/dashboard.html)). It reads AI billing and usage exports and flags AI spend with no named owner. This register supplies those owners.

The link (`register/spend_link.py`) reads build 1's API key list and billing exports, read only, and matches each spend line to a register entry by API key id or tool name. All 14 of build 1's spend lines (6 seat tools and 8 API keys) match a register entry. The 6 free or built-in tools are the ones build 1 cannot see. Its result, NZ$3,128, is the same figure build 1's own dashboard shows. If build 1 is not on the computer, the link uses a saved copy of those lines in `data/spend_lens_snapshot.csv`.

## How to run it

You need Python 3.13 (from Homebrew on a Mac: `brew install python@3.13`). In Terminal, from this folder:

1. Create a private Python setup for this project: `/opt/homebrew/bin/python3.13 -m venv .venv`
2. Install what it needs: `.venv/bin/pip install -r requirements.txt`
3. Build everything: `.venv/bin/python run.py`
4. Check it: `.venv/bin/python -m pytest`

Step 3 writes the four outputs to `output/` and `docs/`, and the three guides to `guides/`. It runs offline and needs no API keys.

To change the form, edit `intake/questions.yaml` and run step 3 again: the guides update to match. To change the register, edit `data/register.csv`.

## What is an assumption

- Review intervals: 12, 6 and 3 months by tier.
- A "Not sure" answer counts as the riskier answer: Yes for personal information, sensitive information and vendor training, and offshore for data location.
- Duplicate check thresholds: tool names 85% similar, or purposes sharing at least half their key words.
- What Ashby treats as personal and sensitive information is a fictional company policy, set out in the [personal information page](docs/personal-information.md). Grouped survey results count as not personal at groups of 10 or more.
- The register is judged as at 1 December 2026, a fixed date so the demo gives the same result every run.
- The exchange rate, NZ$1.70 per US$1, comes from build 1, where it is illustrative and not a market rate.
- Costs for tools that appear in build 1 are its November 2026 figures. Every other cost, owner, date and vendor answer in the register is made up.

Every other number is calculated from the synthetic data.

## Data

- `data/register.csv`: 20 fictional register entries.
- `data/new_requests.csv`: 3 sample intake requests (one Low, one High, one caught by the duplicate check).
- `data/spend_lens_snapshot.csv`: build 1's spend lines, saved on each run.

*Fictional company. Synthetic data.* Ashby Garden Supplies is not a real business. Every person, amount and vendor answer is made up. Real vendor and product names are used only to make the example realistic; their answers in the register are invented and say nothing about those vendors' actual terms.

## Licence

MIT. See [LICENSE](LICENSE).
