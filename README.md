# Enterprise Healthcare Data Platform

Canonical enterprise engineering reference architecture for a US healthcare data aggregation and application platform. Status: draft; not production certified.

## Design baseline
- Snowflake: authoritative unified client clinical history.
- PostgreSQL: authoritative platform-owned transactional records and identity/consent workflows where applicable.
- S3: original client files, medical media and historical structured projections.
- MongoDB Atlas: operational read models, recent two years of clinical data plus historical metadata/pointers.
- Elasticsearch: selective keyword and full-text search projection; S3 federation is an optional POC subject to feature maturity and testing.
- Redis: non-authoritative cache.
- Kafka: versioned change distribution; idempotent consumers, deletion propagation and reconciliation.

AWS-oriented, multi-tenant design. Data volume tiers over ten years: small <10 TB, medium 10–<50 TB, large 50–100 TB, enterprise >100 TB. Boundary at 50 TB is assigned to large as a proposed convention. Capacity depends on measured workloads and isolation needs, not volume alone.

See [enterprise architecture](architecture/M02-reference-architecture.md) and [decision records](architecture/decisions.md).

## Project controls
Use only synthetic data and isolated nonproduction tests. No PHI, customer secrets, paid provisioning or production deployments. No claims of HIPAA compliance or production readiness without independent approval and recorded evidence. Clinical decision support requires independent clinical validation.

See [master roadmap](MASTER-TOC.md), [milestone tracker](MILESTONES.md), [requirements](business-requirements/M01-requirements.md), and [validation log](validation/README.md) as they are added.

M03 is in progress: [canonical model](data-model/M03-canonical-model.md), [storage mapping](data-model/M03-storage-mapping.md). Local contract runtime validation remains pending.
