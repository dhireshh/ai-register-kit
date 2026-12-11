# Build the AI tool intake in Microsoft Forms and Power Automate

*Fictional company. Synthetic data.* Generated from `intake/questions.yaml` by `python run.py`. Do not edit by hand; change the questions file and run it again.

What counts as personal information: [Ashby's personal information page](../docs/personal-information.md).

This builds the same intake as the demo: a Microsoft Form for requests, a Power Automate flow that works out
the risk tier and sends each request to the right approver, and a SharePoint list that is the register.
You need a Microsoft 365 work account with Forms, Power Automate and a SharePoint site. The Forms trigger
and action names were checked against Microsoft Learn in December 2026. Other button names are from the
current Microsoft 365 screens as best known and are not checked against a live tenant; Microsoft moves
buttons often, so if a label differs slightly, look for the nearest match.

## Part 1: the SharePoint list (the register)

Where: in your browser, on the SharePoint site your finance or operations team uses.

1. Select **+ New**, then **List**, then **Blank list**. Name it `AI register` and select **Create**.
2. The list starts with a **Title** column. Rename it: select the **Title** column heading, then
   **Column settings**, then **Edit**, and change the name to `Tool name`. Select **Save**.
3. For each row below (skip the first, which is now `Tool name`), select **+ Add column**, choose the type,
   select **Next**, type the name, add the choices where listed, and select **Save**.

| Column name | Type | Choices |
|---|---|---|
| Vendor | Single line of text | - |
| Purpose | Multiple lines of text | - |
| Owner team | Choice | Customer service, Finance and HR, Marketing, Warehouse and dispatch, Website and app |
| Business owner | Single line of text | - |
| Cost NZD a month | Number | - |
| Data in | Multiple lines of text | - |
| Personal information | Choice | Yes, No, Not sure |
| Sensitive information | Choice | Yes, No, Not sure |
| Output audience | Choice | Staff only, Customers or the public |
| Decisions about people | Choice | Yes, No |
| Vendor data location | Choice | New Zealand, Australia, United States, Other overseas, Not sure |
| Vendor trains on data | Choice | Yes, No, Not sure |
| Risk tier | Choice | High, Medium, Low |
| Approval status | Choice | Pending, Approved, Rejected |
| Approved on | Date and time | Date only |
| Next review | Date and time | Date only |

4. Create a second blank list named `AI approvers` with two columns: `Role` (Single line of text) and
   `Email` (Single line of text). Add one row each for: each team manager (role `Team manager: <team name>`),
   `Finance manager`, `Privacy officer` and `Leadership team` (a shared mailbox or the CEO's address).

## Part 2: the form

Where: in your browser at forms.office.com, signed in with your work account.

1. Select **New Form**. Title: `New AI tool request`.
2. Select the description box under the title and paste: Use this form before your team starts using any AI tool, including free tools and AI features switched on inside software we already pay for. It takes about five minutes. Not sure what counts as personal information? See "What counts as personal information at Ashby Garden Supplies".
   Add the link to the personal information page after it.
3. Add the 13 questions below in order. For each one select **+ Add new** (or **Add new question**), pick
   the type, type the question, and switch on **Required**. For a choice question, type each option.

| # | Question | Forms question type | Required | Options | Register column |
|---|---|---|---|---|---|
| 1 | What is the AI tool called? | Text | Yes | - | Tool name |
| 2 | Which company provides it? | Text | Yes | - | Vendor |
| 3 | What will it do for your team? | Text, with Long answer switched on | Yes | - | Purpose |
| 4 | Which team will own it? | Choice | Yes | Customer service, Finance and HR, Marketing, Warehouse and dispatch, Website and app | Owner team |
| 5 | Who is the business owner? | Text | Yes | - | Business owner |
| 6 | What will it cost each month, in NZ dollars? | Text, with the Number restriction | Yes | - | Cost NZD a month |
| 7 | What data will go into it? | Text, with Long answer switched on | Yes | - | Data in |
| 8 | Does that data include personal information? | Choice | Yes | Yes, No, Not sure | Personal information |
| 9 | Does it include anything from the sensitive list? | Choice | Yes | Yes, No, Not sure | Sensitive information |
| 10 | Who sees what the tool produces? | Choice | Yes | Staff only, Customers or the public | Output audience |
| 11 | Does it make or inform decisions about people? | Choice | Yes | Yes, No | Decisions about people |
| 12 | Where does the vendor store the data? | Choice | Yes | New Zealand, Australia, United States, Other overseas, Not sure | Vendor data location |
| 13 | Does the vendor train its AI on customer data? | Choice | Yes | Yes, No, Not sure | Vendor trains on data |

4. For the cost question: select the **...** (More settings for this question) on the question, choose
   **Restrictions**, then **Number**.
5. For each question with help text: select **...** on the question, choose **Add subtitle**, and paste
   the help text below.
6. Select **...** (top right), then **Settings**. Choose **Only people in my organisation can respond**.
7. Select **Collect responses** and copy the link to share with staff.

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

## Part 3: the flow (tier, approval, register)

Where: in your browser at make.powerautomate.com, signed in with the same work account.

1. Select **+ Create**, then **Automated cloud flow**. Name it `AI tool intake`. In the trigger search, type
   `Forms`, pick **When a new response is submitted**, and select **Create**.
2. In the trigger, choose your form from the **Form Id** list.
3. Select **+** under the trigger, then **Add an action**. Search `Forms` and add **Get response details**.
   Set **Form Id** to your form and **Response Id** to the **Response Id** from the trigger (dynamic content).
4. Add the action **Initialize variable**: Name `Tier`, Type **String**, Value `Low`.
5. Work out the tier with two **Condition** actions. Use **Add** then **Add group** to build the OR and AND
   parts. The rules are:

- **High**: the sensitive list answer is Yes or Not sure, OR decisions about people is Yes, OR all three of:
  personal information is Yes or Not sure, data location is not New Zealand, and vendor training is Yes or Not sure.
- **Medium**: not High, and personal information is Yes or Not sure, OR customers see the output.
- **Low**: everything else.

   - Condition 1 (Medium): if personal information is equal to `Yes` OR `Not sure`, OR who sees the output is
     equal to `Customers or the public`: in the **True** branch add **Set variable**, `Tier` = `Medium`.
   - Condition 2 (High), after Condition 1: if the sensitive list answer is `Yes` OR `Not sure`, OR decisions
     about people is `Yes`, OR a group where personal information is `Yes` or `Not sure` AND data location is
     not equal to `New Zealand` AND vendor training is `Yes` or `Not sure`: in the **True** branch add
     **Set variable**, `Tier` = `High`.
6. Add **Get items** (SharePoint): Site Address = your site, List Name = `AI approvers`. You will pick
   approver emails from it with **Filter array** on `Role`.
7. Add a **Switch** action on the `Tier` variable, with three cases:

   - **Low**: Team manager approves. Review every 12 months (Assumption).
   - **Medium**: Finance manager approves the cost; privacy officer checks data use. Review every 6 months (Assumption).
   - **High**: Privacy officer checks first; leadership team approves before purchase. Review every 3 months (Assumption).

   In each case add **Start and wait for an approval** (Approvals). Approval type: **Approve/Reject - First to
   respond**. Title: `AI tool request: ` plus the tool name. In **Details**, add the answers from **Get response
   details** and the tier. Assigned to:
   - Low: the team manager for the owner team.
   - Medium: the finance manager, then a second **Start and wait for an approval** for the privacy officer.
   - High: the privacy officer first; then, only if the outcome is `Approve`, the leadership team.
8. After the Switch, add a **Condition**: every approval's **Outcome** is equal to `Approve`.
9. In the **True** branch, add **Create item** (SharePoint): Site Address = your site, List Name =
   `AI register`. Fill each column from **Get response details**. Set `Risk tier` to the `Tier` variable,
   `Approval status` to `Approved`, `Approved on` to the expression `utcNow()`, and `Next review` to the
   expression `addToTime(utcNow(), 12, 'Month')` for Low, `6` for Medium or `3` for High.
10. In the **False** branch, add **Send an email (V2)** (Office 365 Outlook) to the person who submitted the
    form, saying the request was not approved and who to talk to.
11. Select **Save**, then **Test**, choose **Manually**, and submit a test response to the form.

## Part 4: keep reviews on time

Add a second flow: **+ Create**, **Scheduled cloud flow**, run every week. Add **Get items** on `AI register`
with the filter query `NextReview le '@{utcNow()}'` (use the column's internal name), then **Apply to each**
with **Send an email (V2)** to the business owner. This is what makes the 'overdue reviews' list empty.

## Check it matches the demo

Submit the three sample requests in `data/new_requests.csv`. The flow should give NR-01 Low, NR-02 High and
NR-03 Medium. The duplicate check is not in this flow: before approving, the approver searches the register
for the same vendor or a similar purpose (NR-03 matches AR-08, the product description writer).

Sources: [Microsoft Learn, Overview of flows with Microsoft Forms](https://learn.microsoft.com/en-nz/power-automate/forms/overview);
[Microsoft Learn, Common ways to use a form in a flow](https://learn.microsoft.com/en-us/power-automate/forms/popular-scenarios).
