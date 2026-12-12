# Release gates and acceptance checklist
- [ ] Tenant-isolation tests, including cross-tenant case and audit denial.
- [ ] Authentication hardening: bank OIDC/SAML, MFA, key rotation, session revocation.
- [ ] RBAC matrix reviewed by bank security and operations.
- [ ] API signing/mTLS, idempotency, replay protection and rate limiting.
- [ ] Schema, data lineage, quality and duplicate detection tests.
- [ ] Rules have owner, version, rationale, test set, rollback and approval.
- [ ] False-positive/false-negative evaluation on representative authorised data.
- [ ] Model validation, drift monitoring and explainability review before ML use.
- [ ] Human review, correction, appeal and escalation paths tested.
- [ ] Append-only audit export to bank-controlled immutable storage.
- [ ] Encryption, secret manager, backup/restore and incident-response tests.
- [ ] Performance, capacity, availability, disaster recovery and SLA targets agreed.
- [ ] Privacy impact assessment, retention and deletion workflow approved.
- [ ] Independent penetration test and remediation evidence.
- [ ] Bank/PSP integration agreement, legal basis, data fields and operational ownership signed.
No production-ready claim until every mandatory gate has evidence and named approvers.
