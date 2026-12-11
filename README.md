# AI register and intake kit

Most companies have shadow AI: tools that staff picked up to get work done, often in good faith, that nobody has recorded, and you can't govern what you can't see. This kit shows how to get visibility of every AI tool in a business, record what you see in one register, and keep it current as new tools arrive.

*Fictional company. Synthetic data.* Part 2 of a [series of open tools](https://github.com/dhireshh) on getting a return from AI spend.

## Why visibility comes first

The demo company is Ashby Garden Supplies, a fictional online garden supplies business with 200 staff. Its register holds 20 AI tools as at 1 December 2026. Getting all of them into view shows two things a spend review alone would miss.

1. **NZ$3,128 a month of AI spend had no owner. The register matches it to one.** Build 1, the [AI spend lens](https://github.com/dhireshh/ai-spend-lens), shows November 2026 AI spend with no named owner: the customer service chatbot's API bill (US$1,840 at NZ$1.70 per US$1). The register names a business owner for it in the Customer service team, so unowned spend goes from NZ$3,128 a month to NZ$0.
2. **6 AI tools are in use that no invoice would show.** These are free tools, or AI features inside software Ashby already pays for (accounting, design, ecommerce and HR software, a free chatbot and a free writing tool). They cost nothing extra, so they never reach a spend review. 3 of them take in personal information.

Seeing everything also shows what is still open: 2 tools in use without approval, both High risk, and 4 reviews overdue.

## Where to look in a real company

- **Accounts payable and general ledger:** AI subscriptions and API bills paid by invoice.
- **Company card statements and expense claims:** tools bought on a card and claimed back.
- **Sign-in records:** apps staff have connected to their work account, in Microsoft Entra or Google Workspace.
- **AI feature settings in software already paid for:** AI features switched on in accounting, HR, design and other existing tools.
- **A short no-blame staff survey:** what people use day to day, including free tools, asked so people feel safe to answer honestly.

In this demo the register was written as synthetic data, standing in for what those five sources would show.

## Keeping it current

New tools come in through one intake form ([`intake/questions.yaml`](intake/questions.yaml)), 13 questions covering the tool, vendor, purpose, owner, cost, data, personal information, who sees the output, decisions about people, where data is stored and whether the vendor trains on customer data.

The answers set the risk tier, and the tier sets who approves and how often the tool is reviewed:

| Tier | When | Who approves | Review every |
|---|---|---|---|
| High | Sensitive information, decisions about people, or personal information stored offshore by a vendor that trains on it | Privacy officer checks first; leadership team approves before purchase | 3 months (Assumption) |
| Medium | Personal information (not sensitive), or customers see the output | Finance manager approves the cost; privacy officer checks data use | 6 months (Assumption) |
| Low | Everything else | Team manager | 12 months (Assumption) |

A duplicate check flags a request that closely matches a tool already in the register. In the demo, a request for an AI product copy writer is flagged because the register already has one.

Setup guides, generated from the intake questions so they always match:

- [Microsoft Forms and Power Automate, with a SharePoint list as the register](guides/m365-forms-power-automate.md)
- [Jira Service Management form and request type with approvals](guides/jira.md)
- Staff guide: [What counts as personal information at Ashby Garden Supplies](docs/personal-information.md)

## What you end up with

| Output | For | Names people? |
|---|---|---|
| [`data/register.csv`](data/register.csv) | Everyone: every AI tool, its owner team, risk tier and next review | Business owners only |
| [`board_summary.pdf`](docs/board_summary.pdf) | Board: one page with the two findings, tiers, overdue reviews and one recommended action | No, teams only |
| [`register_actions.csv`](docs/register_actions.csv) | Register administrator: each owner's next action | Yes |

[View the sample dashboard](https://dhireshh.github.io/ai-register-kit/dashboard.html), built from the register.

## How to run it

You need Python 3.13 (on a Mac: `brew install python@3.13`). In Terminal, from this folder:

1. `/opt/homebrew/bin/python3.13 -m venv .venv`
2. `.venv/bin/pip install -r requirements.txt`
3. `.venv/bin/python run.py` builds everything, offline, with no API keys.
4. `.venv/bin/python -m pytest` checks it.

To change the form, edit `intake/questions.yaml` and run step 3 again: the guides update to match. To change the register, edit `data/register.csv`.

## How it links to build 1

[Build 1](https://github.com/dhireshh/ai-spend-lens) reads AI billing and usage exports and flags AI spend with no named owner. This kit reads build 1's API key list and billing exports, read only, and matches each spend line to a register entry. All 14 of build 1's spend lines match. If build 1 is not on the computer, a saved copy in `data/spend_lens_snapshot.csv` is used.

## Assumptions

- Review intervals: 12, 6 and 3 months by tier.
- A "Not sure" answer counts as the riskier answer.
- Duplicate check: tool names 85% similar, or purposes sharing at least half their key words.
- What counts as personal and sensitive information is a fictional company policy, set out in the [personal information page](docs/personal-information.md).
- The register is judged as at 1 December 2026, so every run gives the same result.
- The exchange rate, NZ$1.70 per US$1, comes from build 1 and is illustrative, not a market rate.
- Costs for tools in build 1 are its November 2026 figures. Every other cost, owner, date and vendor answer is made up.

Every other number is calculated from the synthetic data. Ashby Garden Supplies is not a real business. Real vendor and product names are used only to make the example realistic; their answers in the register are invented and say nothing about those vendors' actual terms.

## Framework mapping

[How the kit maps to the MBIE Responsible AI Guidance for Businesses and ISO/IEC 42001](guides/framework-mapping.md).

## Licence

MIT. See [LICENSE](LICENSE).

The register covers the AI a company runs. The next layer is the AI its people build: prompts, agents and connectors. That's build 4.
