# Agent Identity Gateway

An enterprise wants to restrict read, draft and payment requests by agent identity. Payment requests are held for review; no payment is executed.

[![CI](https://github.com/HardikPaghdar/ai-agent-identity-permissions-gateway/actions/workflows/ci.yml/badge.svg)](https://github.com/HardikPaghdar/ai-agent-identity-permissions-gateway/actions)

## Run locally

```bash
git clone https://github.com/HardikPaghdar/ai-agent-identity-permissions-gateway.git
cd ai-agent-identity-permissions-gateway
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
export DEMO_CLIENT_SECRET=local-demo-secret
export DEMO_REVIEWER_SECRET=local-review-secret
python -m pytest -q
python -m uvicorn app.main:app --host 127.0.0.1 --port 8000
```

Open http://127.0.0.1:8000 for the dashboard and /docs for interactive API documentation. Environment variables must be exported before starting; .env.example is a reference only.

## Architecture

Browser → FastAPI → JWT validation and policy checks → in-memory audit

## Scope

Signed short-lived JWTs, scoped tool authorization, revocation and separately credentialed review. Shared demo client secret permits choosing either fixture identity; not a production identity provider. No OAuth authorization server, MCP transport, external tool execution or durable audit storage.

Use synthetic data only. Browser interactions have not been independently tested. CI checks API behavior and HTTP serving. See [business case](docs/case-study.md).
