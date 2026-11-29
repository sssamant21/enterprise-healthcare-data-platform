# M03 — Storage mapping and reconciliation
Draft implementation contract; no database integration executed.

| Store | Key / layout | Write authority and projection rule |
|---|---|---|
| Snowflake | tenant_id, entity_type, entity_id, version | Clinical append-only revision ledger plus current view; validate uniqueness in ingestion, not unenforced standard-table constraints |
| PostgreSQL | composite tenant/entity primary key; revision and outbox in same transaction | Platform workflow and consent only; tenant-scoped patient reference registry, not a second clinical authority |
| MongoDB | unique compound tenant_id/entity_type/entity_id; tenant/patient/effective_at read index | Recent clinical records, historical metadata and pointers; conditional version updates, durable tombstone ledger |
| S3 | tenant-scoped opaque object key and immutable version | Raw receipts/media and derived historical manifests; checksum verification; no public URLs |
| Elasticsearch | opaque deterministic ID derived from tenant/type/entity; tenant filter | Approved search fields only, external version checks plus durable deletion ledger; no full clinical mirror |
| Redis | tenant + authorization scope + policy revision + query digest | TTL-bounded cache; invalidate on record and consent changes; never authoritative |
| Kafka | tenant/type/entity key with unambiguous encoding | Versioned change envelope from authorized producer; partition ordering per key, not across entities |

## Reconciliation runbook
1. Scope incident to tenant, entity type and authoritative watermark; pause affected projection writes if integrity is uncertain.
2. Compare authoritative current versions and tombstones against projection versions and canonical digests at the same watermark. Compare projected fields using the versioned projection transform, not full source payload.
3. Classify missing, stale, conflicting, unexpected, and suppressed records. Report counts and opaque correlation IDs only; restrict detailed evidence.
4. Quarantine conflicts and unexpected cross-tenant records; escalate to security/privacy and data owner. Do not overwrite conflicts blindly.
5. Replay approved authoritative changes with idempotent version checks. For records crossing the two-year effective-time cutoff, verify the new destination before removing obsolete serving copies; suppress unauthorized reads throughout.
6. Apply consent and deletion ledgers before restoring reads. Legal hold blocks physical purge, not necessarily access suppression. Do not purge raw receipts or backups without approved policy.
7. Reconcile again at a fixed watermark, verify zero unexplained differences and obtain owner approval before resuming. Preserve audit evidence and track lag.

## Acceptance and limitations
Test missing/stale/conflicting records, duplicate replay, tenant collision, cutoff crossing, legal hold, consent revocation and restore with synthetic data. Database-specific implementation and distributed integration belong to M07–M13. No actual database tests or cost measurements yet. Measure per-entity encoded bytes, index overhead, revision rate, replica factor and projection selectivity before sizing. The two-year cutoff uses UTC calendar arithmetic; leap-day handling must be explicitly tested. No clinical or compliance certification.
