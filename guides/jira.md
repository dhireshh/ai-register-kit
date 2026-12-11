# Build the AI tool intake in Jira Service Management

*Fictional company. Synthetic data.* Generated from `intake/questions.yaml` by `python run.py`. Do not edit by hand; change the questions file and run it again.

What counts as personal information: [Ashby's personal information page](../docs/personal-information.md).

This sets up the same intake as a Jira Service Management request type with a form, an automation rule
that sets the risk tier and approvers, and an approval step in the workflow. Guide only: it has not been
built in a live Jira site. You need Jira Service Management Cloud and project admin rights. Atlassian now
says **work item** where older screens say **issue**; if a label differs slightly, look for the nearest match.

## Part 1: fields for the register

Where: in your browser, in Jira, under **Settings** (the cog, top right), then **Work items** (or **Issues**),
then **Custom fields**.

Create these custom fields, so automation and filters can read the answers:

| Field | Type | Options |
|---|---|---|
| Tool name | Use the built-in **Summary** field | - |
| Vendor | Short text (plain text only) | - |
| Purpose | Paragraph (supports rich text) | - |
| Owner team | Select List (single choice) | Customer service, Finance and HR, Marketing, Warehouse and dispatch, Website and app |
| Business owner | User Picker (single user) | - |
| Cost NZD a month | Number Field | - |
| Data in | Paragraph (supports rich text) | - |
| Personal information | Select List (single choice) | Yes, No, Not sure |
| Sensitive information | Select List (single choice) | Yes, No, Not sure |
| Output audience | Select List (single choice) | Staff only, Customers or the public |
| Decisions about people | Select List (single choice) | Yes, No |
| Vendor data location | Select List (single choice) | New Zealand, Australia, United States, Other overseas, Not sure |
| Vendor trains on data | Select List (single choice) | Yes, No, Not sure |
| Risk tier | Select List (single choice) | High, Medium, Low |
| Next review | Date Picker | - |

Add the fields to the screens your service project uses.

## Part 2: the form and request type

Where: in your service project, **Project settings**.

1. Select **Request types**, then **Create request type**. Name: `New AI tool request`. Pick a work type such as
   **Service request with approvals**, which comes with an approval status in its workflow. Select **Create**.
2. Select **Forms** in Project settings, then **Create form**. Name it
   `New AI tool request`. Add a **Paragraph** of intro text: Use this form before your team starts using any AI tool, including free tools and AI features switched on inside software we already pay for. It takes about five minutes. Not sure what counts as personal information? See "What counts as personal information at Ashby Garden Supplies".
   Add the link to the personal information page.
3. Add these questions in order. For each, pick the field type, type the label, tick **Required**, and for
   choice questions type each option. In the question's settings, set **Linked field** to the matching
   custom field from Part 1 (the Register column below), so the answer is copied onto the request.

| # | Question | Form field type | Required | Options | Register column |
|---|---|---|---|---|---|
| 1 | What is the AI tool called? | Short text | Yes | - | Tool name |
| 2 | Which company provides it? | Short text | Yes | - | Vendor |
| 3 | What will it do for your team? | Paragraph | Yes | - | Purpose |
| 4 | Which team will own it? | Dropdown | Yes | Customer service, Finance and HR, Marketing, Warehouse and dispatch, Website and app | Owner team |
| 5 | Who is the business owner? | Short text | Yes | - | Business owner |
| 6 | What will it cost each month, in NZ dollars? | Number | Yes | - | Cost NZD a month |
| 7 | What data will go into it? | Paragraph | Yes | - | Data in |
| 8 | Does that data include personal information? | Dropdown | Yes | Yes, No, Not sure | Personal information |
| 9 | Does it include anything from the sensitive list? | Dropdown | Yes | Yes, No, Not sure | Sensitive information |
| 10 | Who sees what the tool produces? | Dropdown | Yes | Staff only, Customers or the public | Output audience |
| 11 | Does it make or inform decisions about people? | Dropdown | Yes | Yes, No | Decisions about people |
| 12 | Where does the vendor store the data? | Dropdown | Yes | New Zealand, Australia, United States, Other overseas, Not sure | Vendor data location |
| 13 | Does the vendor train its AI on customer data? | Dropdown | Yes | Yes, No, Not sure | Vendor trains on data |

Help text to paste under each question (as the question subtitle):

1. What is the AI tool called?  
   The product name, for example "Canva Magic Studio" or "Customer service chatbot".
3. What will it do for your team?  
   One or two sentences on the job it does.
5. Who is the business owner?  
   The person who answers for how the tool is used and keeps its review up to date.
6. What will it cost each month, in NZ dollars?  
   Enter 0 if it is free or included in software we already pay for.
7. What data will go into it?  
   For example product lists, customer emails, staff rosters, supplier invoices.
8. Does that data include personal information?  
   Information about a person who could be identified. "Not sure" is treated as Yes.
9. Does it include anything from the sensitive list?  
   Health and injury records (ACC claims, sick leave reasons), bank or card details, IRD numbers, disciplinary records, ethnicity, union membership, or anything about a customer or staff member under 16. "Not sure" is treated as Yes.
11. Does it make or inform decisions about people?  
   For example hiring, rosters, pay, refunds, credit or complaints about a person.
12. Where does the vendor store the data?  
   Anything other than New Zealand counts as offshore. "Not sure" is treated as offshore.
13. Does the vendor train its AI on customer data?  
   Check the vendor's terms or settings. "Not sure" is treated as Yes.

4. Select **Save changes**. Go back to **Request types**, open `New AI tool request`, and add the form on the
   request form tab (Atlassian's help page: 'Add a form to the portal form for a request type'). Save.

## Part 3: set the tier and approvers with automation

Where: **Project settings**, then **Automation**, then **Create rule**.

1. Trigger: **Work item created**. Add a condition: request type equals `New AI tool request`.
2. Add an **IF / ELSE** block in this order, so the first match wins:

- **High**: the sensitive list answer is Yes or Not sure, OR decisions about people is Yes, OR all three of:
  personal information is Yes or Not sure, data location is not New Zealand, and vendor training is Yes or Not sure.
- **Medium**: not High, and personal information is Yes or Not sure, OR customers see the output.
- **Low**: everything else.

   - IF the High rule matches: **Edit work item fields**, Risk tier = High, Approvers = the privacy officer.
   - ELSE IF the Medium rule matches: Risk tier = Medium, Approvers = the finance manager and the privacy officer.
   - ELSE: Risk tier = Low, Approvers = the manager of the owner team (keep a lookup table in the rule,
     or one IF branch per team).
3. Name the rule `AI intake: set tier and approvers` and select **Turn on rule**.

## Part 4: the approval step

Where: **Project settings**, then **Workflows**, then edit the workflow for the work type you picked.

1. Select the **Waiting for approval** status and turn on its approval. Approvers come from the
   **Approvers** field. Choose how many must approve: **all** for Medium (finance manager and privacy
   officer), one for Low.
2. For High, add a second approval status `Waiting for leadership` after `Waiting for approval`. When the
   privacy officer approves, an automation rule (trigger **Work item transitioned**) sets Approvers to the
   leadership team and moves the request into `Waiting for leadership`.
3. When the final approval is given, a rule sets **Next review** to today plus 12, 6 or 3 months (Low, Medium, High; Assumption) with the smart value `{{now.plusMonths(3)}}`.
4. Publish the workflow.

## Part 5: the register view

Save a filter or queue: request type = `New AI tool request` AND status = Approved, with the columns
Tool name, Owner team, Risk tier and Next review. A second queue with `"Next review" <= now()` lists
overdue reviews.

## Check it matches the demo

Raise the three requests in `data/new_requests.csv` from the portal. NR-01 should get Low, NR-02 High and
NR-03 Medium. For duplicates, the approver searches the register queue for the same vendor or purpose before
approving (NR-03 matches AR-08, the product description writer).

Sources: [Atlassian, Add a form to the portal form for a request type](https://support.atlassian.com/jira-service-management-cloud/docs/add-a-form-to-the-portal-form-for-a-request-type);
[Atlassian, What are forms?](https://support.atlassian.com/jira-service-management-cloud/docs/what-are-forms/).
