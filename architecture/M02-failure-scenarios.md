# M02 — Failure-mode acceptance and operational response

Design-stage scenarios; no service-level tests executed. Applies to synthetic nonproduction only. Owners are proposed roles. Incident commander coordinates recovery; privacy/security approves destructive operations. Never use real PHI or production endpoints.

| ID | Fault | Owner | Response | Required acceptance evidence |
|---|---|---|---|---|
| AV-01 | Snowflake unavailable | Ingestion | Pause canonical publication; retain durable raw receipt; replay after recovery | Compare receipt IDs and canonical versions; no missing accepted receipts |
| AV-02 | PostgreSQL failover | DBRE | Fence old writer before promotion; retry by idempotency key | Independent fencing proof; one writer; one business effect |
| AV-03 | Kafka consumer crash | Data Engineering | Commit local effect and checkpoint before acknowledging; retry safely | Crash before and after commit; compare authoritative versions |
| AV-04 | MongoDB outage | Application | Return explicit unavailable response; pause projection; recover from checkpoint | No silent stale clinical response; reconcile before reopening |
| AV-05 | Search outage | Application | Disable search route without blocking transactional APIs | Search unavailable; transaction succeeds |
| AV-06 | Redis outage | Application | Bound cache bypass with admission control; authorize every read | Backend concurrency bounded; excess traffic rejected |
| AV-07 | Historical correction | Data Engineering | Publish newer canonical version and archive manifest; invalidate cache | Old event cannot overwrite new version; compare all applicable projections |
| AV-08 | Cross-tenant request | Security | Deny before cache or storage lookup; audit denial | Negative tests across API, search, object and cache |
| AV-09 | Legal hold | Privacy | Suppress destructive action; retain restricted evidence; evaluate access separately | Hold prevents purge; revoked access remains denied |
| AV-10 | Regional failure | DBRE | Fence primary; restore in quarantine; replay deletion ledger; reconcile before serving | Measure RPO/RTO; independent fencing and restore evidence |

## Common runbook
1. Declare scope, affected tenants, authority and last known checkpoint; freeze destructive changes.
2. Capture sanitized metrics and correlation IDs; do not log clinical payloads.
3. Contain affected routes; preserve durable receipts and publication state; enforce authorization independently of projection health.
4. Recover in quarantine, verify writer fencing where applicable, replay from durable checkpoints and reconcile per tenant, entity and version. Reapply consent and deletion decisions before serving.
5. Reopen gradually with bounded traffic; measure error rate, lag, RPO/RTO and unresolved discrepancies. Escalate rather than silently accepting inconsistency.

## Lab
Run `node --test tests/test_m02_contract.cjs` with Node.js 22+ from repository root. The local model exercises selected decision gates, not actual cloud services. AV-01–10 require separate integration evidence; no production acceptance inferred.
