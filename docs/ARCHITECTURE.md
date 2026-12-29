# Architecture: FDA pre-check for customs brokers

The design on one page. It's still being built, so read this as the plan.
[DISCOVERY.md](DISCOVERY.md) says who it's for and why.

```text
GOAL: find what's missing before the FDA filing, zero guesses
ASSUME: 50 food shipments/day, PDFs, broker does the filing
AUTONOMY: fixed workflow, no agent
1 entry: web page, one PDF per shipment
2 orchestrator: plain Python; read, check, draft email, show
3 models: small = extract; no large one, code drafts the email
4 tools: READ none, the papers go in the prompt
         WRITE none, nothing outside the app changes
5 retrieval: none, two papers fit in one prompt
6 guardrails: answer must fit the form; made-up names blanked
7 human: broker reviews it, sends the email, files with the FDA
8 obs: request ID, cost per call, golden set of 20 shipments
RISKS: seller copied in as the maker, misread digit on a scan
METRICS: mistakes caught, false alarms, time, cost, overrides
```

**What I assumed.** The 50 shipments a day is a placeholder. No broker has given me a real
number yet.

**Where a person has to look.** Made-up names are caught by comparing them with the words on
the page. A scan has no words to compare with, so someone has to check those pages by eye.
