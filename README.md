# AI Dues Collection & Payment Reminder Agent

Five connected n8n workflows turn a customer ledger (baki khata) into a week of collection work. A code-only ageing engine puts every open invoice into Not due, 1-30, 31-60, 61-90 and 90+ day buckets, tracks partial payments and payment promises (kept, broken, coming up), gives each customer an explainable risk score and picks a reminder stage from friendly to final notice. A free AI model writes one WhatsApp and email template per stage in Bangla or English without ever seeing a name, phone number or amount; code fills the real figures, invoice list and payment link and builds a 160-character SMS. Code then plans the next 7 working days (Saturday to Thursday, holidays skipped) with visits grouped by area and calls in priority order, forecasts collections for 4 weeks, and the AI writes a short summary for the owner.

**Live web UI:** https://n8n.saizul.com/webhook/dues-collection  
**n8n form version:** https://n8n.saizul.com/form/demo-dues-collection  
**Case study:** https://saizul.com/project/?id=ai-dues-collection

![Live dashboard: KPIs, owner summary, ageing buckets and customer risk split for a fictional Dhaka wholesaler](screenshots/ui-dashboard.webp)

> **Note:** This public demo runs on free AI models (Groq gpt-oss and OpenRouter free models), so accuracy is limited. With paid, better models the output is much better.
>
> **নোট:** এই ডেমোতে ফ্রি AI মডেল ব্যবহার করা হয়েছে, তাই নির্ভুলতা সীমিত। পেইড ও উন্নত মডেল ব্যবহার করলে আউটপুট অনেক ভালো হবে।

## The problem

Wholesalers, distributors and shop suppliers in Dhaka sell on credit, and the money sits in a ledger. The owner knows roughly who owes the most, but not who is getting dangerous: the shop that paid part and went quiet, the customer who promised Thursday and did not pay, the old 90-day invoice hidden under new ones. Reminders depend on mood, the collector visits whoever is nearby, the same polite message goes to a friendly customer and to one who has broken three promises, and nobody can say how much cash will actually come in next week to pay the suppliers.

## Architecture

```mermaid
flowchart LR
  S0["Ledger CSV in<br/><small>invoices, payments, promises</small>"]
  S1["SW1 · Ageing engine<br/><small>code: buckets, promises, risk score, stage</small>"]
  S2["SW2 · Reminder templates<br/><small>AI per stage, no customer data</small>"]
  S3["Fill + SMS<br/><small>code: amounts, invoices, link, 160 chars</small>"]
  S4["SW3 · 7-day plan<br/><small>code: visits by area, calls, messages</small>"]
  S5["Cash forecast + summary<br/><small>code forecast, AI owner summary</small>"]
  S6["Dashboard<br/><small>charts · reminders · board · CSV</small>"]
  S0 --> S1
  S1 --> S2
  S2 --> S3
  S3 --> S4
  S4 --> S5
  S5 --> S6
  classDef ai fill:#eef0ff,stroke:#5e5ce6
  class S2 ai
  class S5 ai
```

Five workflows: one main workflow with the web UI and JSON API, three sub-workflows, and a separate form-entry workflow (an n8n Form Trigger cannot share a workflow with Respond to Webhook nodes, so the form calls the main workflow through Execute Workflow).

| Entry point | URL | Returns |
|---|---|---|
| Custom web UI | `GET /webhook/dues-collection` | HTML page (in `ui/index.html`), served by a Respond to Webhook node |
| JSON API | `POST /webhook/dues-collection-api` | JSON used by the web UI (CORS enabled, errors returned as `{ok:false,error}`) |
| n8n form | `/form/demo-dues-collection` | Form workflow → main workflow → n8n completion page with the result |

## Workflows (5)

| File | Workflow | What it does |
|---|---|---|
| `workflows/sub-1-ageing-risk-score-code-only.json` | CS-D · Dues · 1 Ageing + risk score (code only) | No AI. Outstanding amount per invoice, days overdue in Asia/Dhaka, ageing buckets, last payment, promise status (upcoming, due today, kept, broken) and a risk score from 0 to 100 with its reasons: age of the oldest invoice, share over 90 days, broken promise, no payment for 30 or 60 days, balance size and an upcoming promise. Each customer gets a stage (Due soon, Friendly, Reminder, Firm, Final notice, Promise follow-up, Broken promise) and a priority rank. |
| `workflows/sub-2-reminder-messages-ai-templates-code-fills-facts-sms.json` | CS-D · Dues · 2 Reminder messages (AI templates, code fills facts + SMS) | A free LLM writes one WhatsApp message and one email per stage, polite to firm, in Bangla or English, using only placeholder tokens, plus an anonymous call-script line for the top customers. Code drops any sentence where the model wrote a number itself, falls back to tested templates, fills the name, amount in lakh format, invoice list, dates (Bangla digits in Bangla) and a payment link, and builds the SMS with a character and segment count (GSM 160 or Bangla Unicode 70). |
| `workflows/sub-3-7-day-collection-plan-cash-forecast-code-owner-summary-ai.json` | CS-D · Dues · 3 7-day collection plan + cash forecast (code) + owner summary (AI) | Code builds the next 7 working days, skipping Fridays and public holidays: promise follow-up calls on the promised day, visits for large Firm, Final notice and Broken promise accounts grouped by area (3 a day), calls in priority order and WhatsApp plus SMS for friendly reminders, with follow-up calls later in the week. A 4-week cash-flow forecast multiplies each balance by a collection probability by stage and risk, timed by the planned action. The free LLM writes the owner summary and actions with number tokens only; code inserts the real figures. |
| `workflows/main-ai-dues-collection-payment-reminder-agent.json` | CASE D · AI Dues Collection & Payment Reminder Agent (public demo · main) | Serves the custom dashboard and a JSON API from one workflow, and is also called by the form workflow. Parses the ledger CSV (comma, semicolon or tab, quoted fields, header aliases, Bangla digits, YYYY-MM-DD or DD/MM/YYYY dates), works with up to 400 invoices and 80 customers, re-bases the sample to today, applies an hourly and daily rate limit, runs the three sub-workflows in order and returns friendly errors as JSON. |
| `workflows/form-entry-public-n8n-form.json` | CS-D · Dues · Form entry (public n8n form) | A separate workflow with an n8n Form Trigger (an n8n form cannot share a workflow with Respond to Webhook nodes). It collects the business name, ledger CSV, reminder language and as-of date, calls the main workflow through Execute Workflow and shows the summary, priority list, plan, sample reminders and forecast on the n8n completion page. |

### Workflow canvases

**Main workflow: web UI, JSON API and form caller share one pipeline of three sub-workflows**

![Main workflow: web UI, JSON API and form caller share one pipeline of three sub-workflows](screenshots/workflow-main.webp)

**Sub-workflow 1: code-only ageing buckets, promise tracking, risk score and stage**

![Sub-workflow 1: code-only ageing buckets, promise tracking, risk score and stage](screenshots/workflow-sw1-ageing.webp)

**Sub-workflow 2: AI reminder templates per stage, filled and guarded by code, SMS built in code**

![Sub-workflow 2: AI reminder templates per stage, filled and guarded by code, SMS built in code](screenshots/workflow-sw2-reminders.webp)

**Sub-workflow 3: 7-day plan and cash forecast in code, owner summary by a free model**

![Sub-workflow 3: 7-day plan and cash forecast in code, owner summary by a free model](screenshots/workflow-sw3-plan.webp)

**Form entry workflow: public n8n form that calls the main workflow**

![Form entry workflow: public n8n form that calls the main workflow](screenshots/workflow-form.webp)

### More screenshots

**Customers by priority with age mix, explainable risk score, reminder stage and promise status**

![Customers by priority with age mix, explainable risk score, reminder stage and promise status](screenshots/ui-priority.webp)

**Reminders per customer: WhatsApp, SMS with character count, email and call-script note in Bangla**

![Reminders per customer: WhatsApp, SMS with character count, email and call-script note in Bangla](screenshots/ui-reminders.webp)

**7-day collection board (visits by area, calls, messages) and the 4-week cash-flow forecast**

![7-day collection board (visits by area, calls, messages) and the 4-week cash-flow forecast](screenshots/ui-plan-forecast.webp)

**The same ledger with English reminders**

![The same ledger with English reminders](screenshots/ui-english.webp)

**Start screen with the sample ledger loaded**

![Start screen with the sample ledger loaded](screenshots/ui-start.webp)

## Try the demo

1. Open the live collection dashboard and press Load sample: 18 invoices of 14 fictional Dhaka shops buying from a wholesaler, with partial payments, a payment promise coming up, two broken promises and invoices up to 4 months old. The dates move to today.
2. Choose Bangla or English reminders and press Plan collections. The dashboard appears in about 10 to 30 seconds.
3. Read the owner summary, the ageing bars and the risk split, then the customer list sorted by priority with the reasons behind every risk score.
4. Click any customer in Reminders to see their WhatsApp text, SMS with character count, email and call-script note, and copy them.
5. Check the 7-day board (visits grouped by area, calls, messages) and the 4-week cash-flow forecast, then download the ageing or call list as CSV.
6. Paste your own ledger with fictional names. Only the required columns are needed: customer, amount and a due or invoice date.

## What it changes

- Every number (ageing, risk score, stage, schedule, forecast) is calculated in code, so it is the same every time
- The AI never sees customer names, phone numbers or amounts; it only writes the tone of each reminder stage
- Broken promises are caught automatically and get their own firmer message and an early visit
- Reminders in natural Bangla or English, with Bangla digits and lakh formatting where it fits
- A realistic week of work for one collector: visits by area, calls in order of priority, no Fridays or holidays
- Cash-flow forecast for the next 4 weeks, so the owner can plan supplier payments
- CSV export of the ageing report and the call and visit list for Google Sheets or a collector phone

## Run it on your own n8n

1. Create two credentials in n8n: **Groq** (free key from console.groq.com) and **OpenRouter** (free key from openrouter.ai). Only free models are used: Groq `openai/gpt-oss-120b` and `openai/gpt-oss-20b`, with OpenRouter `:free` NVIDIA Nemotron as the automatic fallback.
2. Import the JSON files from `workflows/` in this order: the three sub-workflows, then the main workflow, then the form entry:
   - `workflows/sub-1-ageing-risk-score-code-only.json` — CS-D · Dues · 1 Ageing + risk score (code only)
   - `workflows/sub-2-reminder-messages-ai-templates-code-fills-facts-sms.json` — CS-D · Dues · 2 Reminder messages (AI templates, code fills facts + SMS)
   - `workflows/sub-3-7-day-collection-plan-cash-forecast-code-owner-summary-ai.json` — CS-D · Dues · 3 7-day collection plan + cash forecast (code) + owner summary (AI)
   - `workflows/main-ai-dues-collection-payment-reminder-agent.json` — CASE D · AI Dues Collection & Payment Reminder Agent (public demo · main)
   - `workflows/form-entry-public-n8n-form.json` — CS-D · Dues · Form entry (public n8n form)
3. Open every HTTP Request node and select your Groq or OpenRouter credential (the files contain placeholders, never keys).
4. In the main workflow, point each *Execute Workflow* node to the imported sub-workflow, and in the form-entry workflow point *Run the main workflow* to the imported main workflow (n8n may give imported workflows new ids).
5. In the *Serve the web UI* node, change the API URL inside the HTML to your own `/webhook/...-api` address (or regenerate everything from `generator/`).
6. Publish the sub-workflows, then the main workflow, then the form entry, and open the webhook URL in a browser.

`generator/` holds the Python that builds every workflow JSON and the web UI (`SZ_OUT=out python3 projects_e.py`; it imports `szlib.py`, the shared helpers in `projects_c.py`, `ui_e.py` and the shared styles in `ui_c.py` / `ui_b.py`). Every public entry point has an hourly and daily rate limit and validates its input. All sample data is fictional.

## FAQ

**How is the risk score calculated?**  
In code: half the days of the oldest overdue invoice (up to 45 points), up to 20 points for the share of the balance over 90 days, 18 for a broken promise, 5 or 10 for no payment in 30 or 60 days, 8 if nothing was ever paid, 4 or 7 for a balance above BDT 50,000 or 1 lakh, and minus 8 for an upcoming promise. 60 and above is high risk, 35 to 59 medium. The reasons are shown next to each score.

**Does the AI see my customer data?**  
No. The AI only gets the stage names and anonymous facts like "partly paid" or "broke a promise". It writes templates with tokens such as [[NAME]] and [[AMOUNT]], and code fills them with the real data after the AI step. Any sentence where the model wrote a number itself is removed.

**How does the 7-day plan work?**  
It uses the next 7 calendar days without Fridays and public holidays. Promise follow-up calls go on the promised day. Customers at Firm, Final notice or Broken promise with at least BDT 50,000 get a visit, grouped by area, at most 3 visits a day. Other overdue customers get calls in priority order, and friendly reminders go out by WhatsApp and SMS on day one.

**How accurate is the cash-flow forecast?**  
It is a planning estimate, not a promise. Each balance is multiplied by a collection probability for its stage (for example 70% for a friendly reminder, 15% for a final notice), reduced by the risk score, and placed in the week the planned action is likely to bring money in. With your own history the probabilities can be learned per customer.

**Can it send the reminders automatically?**  
In this demo nothing is sent. In production the messages go out through an approved WhatsApp Business or SMS gateway after one tap of approval, the ledger is read from Tally, a POS or Google Sheets every morning, and bKash, Nagad or bank payment notifications close invoices automatically.

**What CSV format does it need?**  
One row per invoice. Required: customer (or customer_id), amount and due_date (or invoice_date with credit days). Optional: paid, last_payment_date, promised_date, promised_amount, area, phone, channel. Common header names are recognised, and dates can be YYYY-MM-DD or DD/MM/YYYY.

## Built by

Saizul Amin — AI agent and automation developer, Dhaka, Bangladesh. Want this connected to your real systems? https://saizul.com/ai-automation-services/ · https://saizul.com/contact/

More live demos: https://saizul.com/ai-automation-projects/

License: MIT
