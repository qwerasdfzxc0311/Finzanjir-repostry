# FINZANJIR — platform architecture foundation
Based on the FINZANJIR V14 15-chapter concept, 16-layer requirements register, bank integration/security architecture supplement and knowledge migration package. This is an early synthetic-data engineering foundation, not a certified banking product and not live bank connectivity.
## Service boundaries
- API gateway: authentication, tenant scope and schema validation. Rate-limit hardening remains a release gate.
- Risk Engine: deterministic, versioned rules; score, reason codes, confidence and missing context.
- Case Management: internal case lifecycle and reviewer notes; no payment or account controls.
- Evidence/Provenance: source ID and timestamp on each analysis; references are not proof.
- Audit: append-only event log in development; production requires tamper-evident external retention.
- Knowledge/AI: grounded retrieval from approved and candidate corpora; candidate sources never become policy automatically.
## Data minimisation
Never collect PAN, CVV, OTP, PIN, passwords or full card credentials. Use bank-issued transaction references and pseudonymous customer/device identifiers only where authorised. Demo mode must use synthetic data.
## Risk semantics
Signal is not proof. Score is not guilt. Case is not a final decision. Bands: 0–30 LOW, 31–60 MEDIUM, 61–80 HIGH, 81–100 VERY_HIGH. A bank or authorised institution retains final authority over transaction decisions, restrictions, recovery and customer communications.
## Deployment path
Local tests → isolated staging → threat model/security review → bank-approved synthetic integration test → limited pilot → independent validation → production approval. No real bank feeds before legal, security, data-processing and operational approvals.
