# M03 — Canonical healthcare data model (v0.1 draft)

## Requirements and ownership
Use tenant-scoped immutable entity IDs; never use a medical record number as a global key. Snowflake owns unified client clinical records; PostgreSQL owns platform-created workflows and consent. S3 owns raw receipts and media bytes; historical structured copies are derived from Snowflake. MongoDB serves the recent two-year clinical window plus historical metadata and authorized object references. Elasticsearch indexes approved fields only; Redis caches authorized responses; Kafka distributes versioned changes.

| Entity | Parent/reference | Authority | Minimum domain attributes |
|---|---|---|---|
| Patient | tenant | Snowflake | source identifiers, birth date, demographic attributes |
| Encounter | patient | Snowflake | type, start/end, status |
| Condition | patient, encounter optional | Snowflake | coding system, code, onset, status |
| Observation | patient, encounter optional | Snowflake | code, value, unit, effective time |
| Procedure | patient, encounter optional | Snowflake | code, performed time, status |
| Medication | patient | Snowflake | code, dose, status |
| Claim | patient | Snowflake | service period, currency, decimal amount |
| Document | patient | Snowflake metadata / S3 bytes | media type, object version, checksum |
| Workflow | patient reference | PostgreSQL | state, assigned role, revision |
| Consent | patient reference | PostgreSQL | purpose, scope, effective period, decision |

All references include tenant and entity type. Patient merge/split is a versioned identity mapping (M05), not a destructive rewrite. Clinical codes retain system and version; preserve original units and normalized values separately. Missing, unknown and withheld are distinct. Financial values use decimal, not binary float.

## Contract and lifecycle
Each record carries tenant_id, entity_type, entity_id, patient_id, version, operation, effective_at, recorded_at, source_system, source_record_id and schema_version. Effective time is clinical time; recorded time is authority commit time. Corrections increment version even for old effective dates. Tombstones carry no clinical payload; deletion ledger survives replay subject to approved retention. Equal version with different content is quarantined; older versions cannot overwrite newer versions. Reinstatement requires an explicitly authorized workflow, not ordinary replay. Source identifiers are scoped by tenant and source. Use opaque IDs in event keys and logs.

Recent-window membership uses effective time and a UTC calendar-year cutoff, not ingestion time. Historical corrections update archive manifests and any affected search/read projections; a correction crossing the cutoff removes obsolete copies. Reconcile by tenant, entity key, version and canonical digest. S3 pointers identify immutable object versions, not public URLs. Legal holds override physical purge; access suppression and physical deletion are separate decisions. Restore must reapply deletion and consent ledgers before serving.

## Security and operations
Derive tenant from verified identity, never request payload alone. Enforce purpose and consent at read time; cache keys include tenant and authorization scope. Encrypt storage and transport, restrict projection fields, and audit access without logging clinical payloads. Quarantine malformed or cross-tenant references with restricted access. Data team owns semantic quality; application team owns workflow invariants; DBRE owns storage reliability and recovery; privacy/security approve retention and access policy.

## Capacity
Measure bytes per entity, revisions per year, relationship fan-out, projection selectivity and event rates using synthetic representative workloads. Ten-year tiers: small <10 TB; medium 10–<50 TB; large 50–100 TB inclusive; enterprise >100 TB. Logical copies overlap; physical capacity requires compression, replicas, indexes and backup measurements.

## Lab and acceptance
Use synthetic records only. Implement schema and executable validation next: required fields, UTC timestamps, authority/type pairing, tenant-scoped references, positive versions, tombstone payload exclusion, historical correction and replay. Run locally without cloud credentials. Acceptance requires passing recorded tests, domain-owner review, terminology mapping review, and later integration evidence for authorization, deletion and reconciliation. This draft is not an executable schema or clinical interoperability certification.

Reference baseline: [FHIR R4 4.0.1](https://hl7.org/fhir/R4/), [JSON Schema 2020-12](https://json-schema.org/draft/2020-12), [PostgreSQL 18](https://www.postgresql.org/docs/18/). Versioned reference pointers; conformance and link verification pending. FHIR mapping belongs to M04.
