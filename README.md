# FINZANJIR — Financial Risk Signal & Case Platform

A bank-oriented platform foundation for explainable financial-risk signals, evidence provenance, human-reviewed cases and auditability.

**Current status:** early engineering foundation / synthetic-data demo. Not production-ready, not certified, and not connected to real banks.

## Start locally
```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
uvicorn backend.main:app --reload
```
Open `http://127.0.0.1:8000/docs`; health: `GET /health`.
Get a synthetic demo token: `POST /api/v1/demo/session?role=analyst` (or `reviewer`). Use it as `Authorization: Bearer <token>`.

## Initial endpoints
- `POST /api/v1/transactions/analyze` — deterministic explainable demo risk evaluation and case creation.
- `GET /api/v1/cases` and `GET /api/v1/cases/{id}` — tenant-scoped case review.
- `POST /api/v1/cases/{id}/review` — reviewer/admin records a human disposition.
- `GET /api/v1/audit` — reviewer/admin audit events.

## Non-negotiable boundaries
- Signal is not proof; score is not guilt; a case is not a final decision.
- FINZANJIR does not block cards/accounts or reverse transactions.
- Never store CVV, OTP, PIN, passwords or full card credentials.
- Use synthetic data until a bank authorises a specific integration and data scope.
- A bank or authorised institution retains all final decision authority.

See `docs/architecture.md`, `docs/layers.md`, `docs/source-register.md` and `docs/release-gates.md`.
