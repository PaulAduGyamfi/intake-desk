# Architecture: FDA pre-check for customs brokers

The design on one page. It's still being built, so read this as the plan.
[DISCOVERY.md](DISCOVERY.md) says who it's for and why.

## Workflow

```mermaid
flowchart TD
    pdf["PDF: invoice and<br/>bill of lading"]
    words["Get the words<br/>ingest.py"]
    form["AI fills in the form<br/>extract.py"]
    printed["Remove made-up names<br/>printed.py"]
    checks["Run six checks<br/>checks.py"]
    missing{"Anything missing?"}
    clear["Show 'nothing missing'<br/>pages.py"]
    fda["Broker reviews it and<br/>files it with the FDA"]
    draft["Draft the email<br/>letter.py"]
    gaps["Show what's missing<br/>pages.py"]
    email["Broker reviews it and<br/>emails the customer"]
    hand["Broker checks the<br/>papers by hand"]

    pdf --> words --> form --> printed --> checks --> missing
    missing -->|No| clear --> fda
    missing -->|Yes| draft --> gaps --> email
    email -->|Customer replies| fda
    words -.->|Can't read it| hand
    form -.->|AI fails| hand

    classDef code fill:#dbeafe,stroke:#1d4ed8,color:#172554
    classDef ai fill:#e9d5ff,stroke:#7e22ce,color:#3b0764
    classDef outside fill:#e5e7eb,stroke:#4b5563,color:#111827
    class words,printed,checks,missing,clear,draft,gaps code
    class form ai
    class pdf,fda,email,hand outside
```

Blue is plain code, purple is the one AI step, and gray is outside the app. If the papers can't
be read, the broker gets a list of the six things to check by hand.

## Outline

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
