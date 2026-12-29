# intake-desk

[![ci](https://github.com/PaulAduGyamfi/intake-desk/actions/workflows/ci.yml/badge.svg)](https://github.com/PaulAduGyamfi/intake-desk/actions/workflows/ci.yml)

Checks import papers before they go to the FDA. It reads an invoice and a bill of lading,
finds what's missing, and writes the email asking the customer for it.

**Status: being built.** This is a demo for customs brokers. It uses made-up papers only, and
it isn't connected to any broker or to the FDA.

## How it will work

1. **Read.** An AI model copies what's printed on the papers into a fixed form. It doesn't
   judge anything.
2. **Check.** Six plain rules look for what's missing. They come from the FDA's list of
   [common mistakes](https://www.fda.gov/industry/entry-submission/common-entry-submission-errors).
3. **Ask.** It writes one email that covers everything the customer still has to send. A
   person decides whether to send it.

It won't file anything, choose FDA or tariff codes, or replace a licensed broker. The thinking
behind it is in [docs/DISCOVERY.md](docs/DISCOVERY.md), and the design is in
[docs/ARCHITECTURE.md](docs/ARCHITECTURE.md).

## Run it

Needs [uv](https://docs.astral.sh/uv/).

```bash
make setup
cp .env.example .env   # add a model key if you want to read new papers
make dev               # http://127.0.0.1:8000
```

| Command | What it does |
|---|---|
| `make test` | Run the tests. No API key needed |
| `make lint` | Check style and types |
| `make fmt` | Fix formatting |
| `make deploy` | Deploy to Google Cloud Run |
| `make dashboard` | Show cost, speed and errors in Grafana. Needs Docker |

## Where things go

| Path | What's there |
|---|---|
| `src/app/core/` | The rules. No FastAPI or AI code here |
| `src/app/main.py` | The web app |
| `prompts/` | What the model is told |
| `docs/` | Why it exists, and the decisions behind it |

Built on [fde-template](https://github.com/PaulAduGyamfi/fde-template) and
[llmkit](https://github.com/PaulAduGyamfi/llmkit), my small library for calling AI models.
