# M01 — Workload classification and acceptance traceability

Draft assumptions, not customer measurements. Decimal TB (10^12 bytes). Ten-year source volume: small <10 TB; medium 10–<50 TB; large 50–100 TB; enterprise >100 TB. The 50 TB boundary belongs to large; 100 TB belongs to large. No automatic isolation decision based solely on volume.

| Workload | Authority / serving | Inputs to sizing |
|---|---|---|
| Patient lookup and history | Snowflake / MongoDB + S3 | Peak QPS, patient record size, hot working set, historical access rate |
| Keyword and full-text search | Snowflake / Elasticsearch | Indexed fields, query concurrency, update rate, shard fan-out, relevance |
| Care plan, consent and appointment writes | PostgreSQL | TPS, transaction duration, lock contention, WAL, connection pool |
| Clinical ingestion | S3 raw / Snowflake | Daily bytes, peak burst, late corrections, source contracts |
| Synchronization | Kafka / derived stores | Events/s, event bytes, replay window, lag, consumer capacity |
| Reporting and claims | Snowflake | Concurrent queries, scanned bytes, warehouse credits |
| Media and historical access | S3 | Object size/count, retrieval latency, request cost, legal holds |
| Cache | Redis | Hit ratio, key cardinality, TTL, invalidation lag |

## Illustrative sizing inputs
For a 50 TB ten-year source dataset, assuming uniform annual growth and 60% structured data, annual source growth is 5 TB; recent two-year structured data is 6 TB logical; historical structured data is 24 TB logical. A 5% search projection of structured data is 1.5 TB before index expansion and replicas. These are overlapping copies, not additive source volume. Measure compression, indexes, replicas, backups, headroom, traffic, egress and costs independently. No prices or node counts are certified.

## Traceability and test ownership
All tests use synthetic tenants A/B, overlapping record identifiers and no real PHI. The test identifiers below are planned, not executed.

| Requirement | Test | Expected result | Responsible |
|---|---|---|---|
| BR-001 | T01 | Recent and historical history joins without duplicate versions | Data |
| BR-002 | T02 | Ambiguous identity quarantined; merge/unmerge auditable | Data |
| BR-003 | T03 | Tenant B cannot read/write/search/export tenant A, including cache | App/Security |
| BR-004 | T04 | Invalid profile quarantined; valid fixture accepted | Data |
| BR-005 | T05 | Five-year-old correction wins over stale replay | Data |
| BR-006 | T06 | Exact and phrase search returns authorized results; benchmark p95 | App |
| BR-007 | T07 | Duplicate and missing events detected; reconciliation converges | Data |
| BR-008 | T08 | Revoked consent blocks access even if cache contains old data | App/Security |
| BR-009 | T09 | Hold blocks deletion; authorized tombstone prevents resurrection | Data/Privacy |
| BR-010 | T10 | Isolated restore records measured RPO/RTO | DBRE |
| BR-011 | T11 | Reproducible cohort and care plan event | Data/App |
| BR-012 | T12 | Corrected claims reconcile with payments | Data |
| BR-013 | T13 | Object access scoped, expiring and integrity checked | App |
| BR-014 | T14 | Synthetic research cohort and independently evaluated model | Clinical/AI |
| BR-015 | T15 | PostgreSQL transaction and outbox atomic; duplicate retry harmless | App/DBRE |

## Incident and acceptance procedure
On suspected cross-tenant exposure, stop affected serving traffic, preserve protected evidence, escalate to security/privacy, and resume only after authorized review. On version mismatch, quarantine affected events, compare against the domain authority, replay idempotently and reconcile before restoring normal freshness status. Never silently serve stale clinical data as current.

Business/clinical owners approve use cases and safety; Data approves contracts and quality; Application approves access and transaction behavior; DBRE approves capacity and recovery; Security/Privacy/Legal approve controls and retention. Actual approvals remain pending. SLOs from the requirements catalog are candidates and require workload-specific measurement. M02 design may proceed with documented assumptions once the M01 engineering package is complete; stakeholder acceptance remains a separate gate.
