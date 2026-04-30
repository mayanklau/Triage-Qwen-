# Qwen Cyber Triage Agent

A working LangGraph SOC triage agent that uses bundled cyber incident data as its triage knowledge base and can call a Qwen 27B-class instruct model through any OpenAI-compatible endpoint.

The local demo runs even without a model server by using a deterministic analyst fallback. When `QWEN_BASE_URL` is set, the report-drafting node calls your configured Qwen model.

## What It Does

- Retrieves relevant cyber playbook entries from `data/cyber_knowledge.jsonl`
- Classifies incident category, disposition, severity, and confidence
- Recommends containment, evidence preservation, scoping, and escalation steps
- Uses LangGraph nodes for retrieval, classification, actioning, Qwen report drafting, and finalization
- Ships sample incidents for ransomware, phishing, and cloud IAM abuse

## Quick Start

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
python -m cyber_triage_agent.cli --sample demo-ransomware
```

Launch the browser UI:

```bash
cyber-triage-ui
```

Then open `http://127.0.0.1:8000`.

Structured output:

```bash
python -m cyber_triage_agent.cli --sample demo-cloud --json
```

Run tests:

```bash
pytest
```

## Production Run

The app exposes health and readiness endpoints:

```bash
curl http://127.0.0.1:8000/api/healthz
curl http://127.0.0.1:8000/api/readyz
```

Container run:

```bash
docker compose up --build
```

Important runtime variables:

```bash
APP_ENV=production
HOST=0.0.0.0
PORT=8000
LOG_LEVEL=info
ALLOWED_ORIGINS=https://your-ui.example.com
```

## Use With Qwen 27B

Create `.env` from `.env.example`:

```bash
cp .env.example .env
```

Then set an OpenAI-compatible endpoint:

```bash
QWEN_BASE_URL=http://localhost:8000/v1
QWEN_MODEL=Qwen/Qwen2.5-27B-Instruct
QWEN_API_KEY=local-key
```

Any server that exposes `/v1/chat/completions` should work, including vLLM, LM Studio, OpenRouter, or a hosted internal endpoint. If your provider uses a different Qwen model id, put that exact id in `QWEN_MODEL`.

## Custom Incident

Create a JSON file:

```json
{
  "id": "case-1001",
  "title": "Suspicious PowerShell beacon",
  "description": "A workstation launched encoded PowerShell and connected to a rare external domain.",
  "source": "EDR",
  "asset": "WIN-443",
  "observables": ["powershell -EncodedCommand", "rare domain", "rundll32"],
  "user": "a.patel"
}
```

Run:

```bash
python -m cyber_triage_agent.cli --incident-json case-1001.json
```

## Project Layout

```text
cyber_triage_agent/
  graph.py       LangGraph workflow
  knowledge.py   cyber playbook retrieval
  llm.py         Qwen-compatible LLM adapter plus local fallback
  schemas.py     typed incident and result models
  cli.py         demo CLI
data/
  cyber_knowledge.jsonl
  sample_incidents.json
tests/
  test_agent.py
```

## Note On "Training"

This repo does not fine-tune a 27B model locally. Instead, it packages domain-specific cyber triage data and injects the relevant entries into the LangGraph workflow as retrieval context. That gives you a working, auditable prototype immediately, while still letting the report node use a Qwen 27B-class model when available.
