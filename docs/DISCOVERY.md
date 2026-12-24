# Discovery Notes: Larkspur Health Billing, AP Invoice Entry

**Contact:** Dana, Accounts Payable Manager
**Date:** 2026-12-24
**Goal:** Assess automating vendor invoice entry

---

## Current process (as described)

1. Invoices arrive, mostly in a shared AP email inbox. Some still come by mail.
2. Paper invoices are scanned first.
3. A clerk identifies the vendor and looks it up in the AP system.
4. The clerk keys in vendor, invoice number, date, amount and GL code.
5. If there is a PO, the clerk checks the invoice against it.
6. Invoices over a set amount go to a department head for approval.
7. Approved invoices go into the payment run.

## Volume and staffing

| Metric | Value | Confidence |
|---|---|---|
| Clerks on invoice entry | 6 | Stated |
| Invoices per day | ~300 | Stated |
| Time per invoice | ~4 min when clean, longer with exceptions | Stated |
| Month-end spike | "maybe 20–30%" over the last few days | Dana's guess; she offered to pull real data |
| Error rate | Unknown, not tracked formally | Dana says most entries are fine and "a small handful each week" aren't |

**Rough math:** 300 × 4 min = 1,200 min, about **20 hours of keying a day**, or roughly 2.5 FTE of the team's time.

## Where the 4 minutes go (Dana's estimate, not measured)

- Reading the invoice and finding fields. Every vendor's layout is different, and this is the biggest share.
- Looking up the vendor in the AP system
- Choosing the GL code
- Duplicate checks: some clerks search for the invoice number, but **not consistently**
- Paper invoices take longer because of scanning and poor legibility

## Pain points and risk

- **Wrong amounts and duplicate payments are the two errors Dana can't afford.** Date and GL errors are annoying but recoverable.
- **Duplicate incident last year: $40k overpaid.** The same invoice arrived twice in different formats (emailed and mailed), two clerks each entered it, and nobody caught it until the vendor statement didn't reconcile. Some was recovered through vendor credits over a few months. It was escalated to the CFO, and it's the main reason Dana took this meeting.
- Fatigue and volume cause mistakes, and month-end makes it worse. Work sometimes slips into the following week.

## Stakeholder signals

- Dana is busy and skeptical after earlier vendor pitches. She doesn't want "a tool that makes more work than it saves."
- She wants any proposal on **one page** that people outside AP can understand, because it will go to leadership.
- Her parting comment was that the clerks "will want to know what's going on." See the gaps below.

## Follow-up answers

- **Paper vs. digital:** About **8% are scanned paper** (~24/day). The other **~92% are digital PDFs** (~276/day). Most volume can be text-extracted directly, and OCR only matters for a small tail.
- **AP system integration:** The AP system **can import a CSV. There is no API.** The output of automation is a validated CSV that someone imports, which means no write-back or real-time lookups through an API.
- **CFO approval bar:** The CFO will only approve if **amounts on auto-processed invoices are at least 99% correct.** That is the success criterion. Anything the system isn't confident about has to go to human review instead of being auto-processed.
- **Team concerns:** Dana is **worried the clerks will lose their jobs.** This is a real adoption risk. The proposal should present automation as removing keying and catching errors, with clerks moving to exception review, duplicate checks and vendor follow-up.

## Design implications

- Run duplicate detection on vendor, invoice number, amount and date, using fuzzy matching across email and mail copies, before anything goes into the CSV. This targets the $40k failure directly.
- Route by confidence. High-confidence invoices go straight into the CSV, and low-confidence or scanned ones go to a clerk review queue. Measure amount accuracy against the 99% bar on a pilot set before going live.
- Validate the CSV before import: required fields, vendor matched to master, amount checked against PO where one exists.
- Start with digital PDFs from top-volume vendors, then expand.