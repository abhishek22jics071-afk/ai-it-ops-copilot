# AI IT Ops Copilot

An AI-powered assistant for IT operations: it reads infrastructure incident
data and uses Claude to explain *why* something broke, summarize a shift's
events for handover, and answer plain-English questions about your
infrastructure history. It also includes a real (non-AI) statistical
anomaly detector for catching metric spikes early.

This is the AI layer on top of my companion project,
[it-infrastructure-monitoring](../it-infrastructure-monitoring) — that
project detects and auto-fixes problems; this one explains them and lets
you talk to your infrastructure like a colleague.

## Why this project

Anyone can call an LLM API. The useful skill is **knowing what to feed it
and what to do when it's not available** — this project is built around
that: real retrieval of incident context, tight prompts, and a genuine
offline fallback so it's never a black box or a single point of failure.

## Features

| Command | What it does |
|---|---|
| `python cli.py rca` | AI root-cause analysis for each recent incident |
| `python cli.py summary` | AI-generated shift-handover summary across all incidents |
| `python cli.py chat` | Interactive Q&A — ask questions about your infrastructure in plain English |
| `python cli.py anomalies` | Runs a real statistical (z-score) anomaly detector on a metric stream — no AI/API needed |

## Quick start

No installation needed beyond Python itself — everything runs on the standard library.

```bash
# Works immediately, no API key required (offline/demo mode):
python cli.py anomalies
python cli.py rca
python cli.py chat
```

In offline mode, AI commands clearly label their output as a placeholder
so you always know whether you're seeing a real model response or not.

## Enabling real AI responses

1. Get an API key from **console.anthropic.com**
2. Set it as an environment variable:
   ```bash
   # macOS/Linux
   export ANTHROPIC_API_KEY=your-key-here

   # Windows (Command Prompt)
   set ANTHROPIC_API_KEY=your-key-here
   ```
3. Run any command again — responses now come from Claude live.

## Using real data from the monitoring project

If you've run the companion `it-infrastructure-monitoring` project, point
this at its database instead of the bundled sample data:

```bash
python cli.py rca --db ../it-infrastructure-monitoring/data/incidents.db
python cli.py chat --db ../it-infrastructure-monitoring/data/incidents.db
```

## Project structure

```
ai-it-ops-copilot/
├── cli.py                     # command-line entry point
├── app/
│   ├── llm_client.py          # Claude API wrapper + offline fallback
│   ├── rca_engine.py          # root-cause analysis + shift summaries
│   ├── chat_assistant.py      # retrieval-augmented Q&A over incidents
│   ├── anomaly_detector.py    # rolling z-score anomaly detection (pure stats, no AI)
│   └── incident_loader.py     # loads from JSON or the monitoring project's SQLite
├── demo_data/
│   └── sample_incidents.json  # sample data so it runs standalone
└── .env.example
```

## What this demonstrates (for interviews)

- Practical LLM integration: prompt design, system/user role separation,
  and grounding responses in retrieved data instead of letting the model
  invent facts
- Understanding that AI features need a safe fallback path — this app
  never breaks or costs money just because a key isn't set
- Classic statistical ML (z-score anomaly detection) used where it's the
  right tool, instead of reaching for an LLM for everything
- Designing for composability: this project plugs directly into a
  separate infrastructure-monitoring system rather than being a one-off script
