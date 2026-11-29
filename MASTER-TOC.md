# Master roadmap

Each milestone delivers requirements, architecture, implementation/lab, controls, tests, runbooks and evidence as applicable. Security and governance are cross-cutting. See [tracker](MILESTONES.md).

| ID | Scope |
|---|---|
| M01 | [Business requirements and use cases](business-requirements/M01-requirements.md) |
| M02 | [Enterprise architecture](architecture/M02-reference-architecture.md) |
| M03 | [Canonical healthcare data model](data-model/M03-canonical-model.md) |
| M04 | FHIR and interoperability |
| M05 | EMPI |
| M06 | Ingestion and raw S3 lake |
| M07 | Snowflake canonical data |
| M08 | Kafka synchronization |
| M09 | MongoDB operational read models |
| M10 | PostgreSQL transactional services |
| M11 | Historical S3 and lakehouse |
| M12 | Elasticsearch search and federation POC |
| M13 | Redis caching |
| M14 | APIs and microservices |
| M15 | Analytics and data products |
| M16 | Governed AI/ML |
| M17 | Security, governance and compliance |
| M18 | Sizing and FinOps |
| M19 | DBRE/SRE, observability and HA/DR |
| M20 | End-to-end acceptance |

M01 supplements: [workload and traceability](business-requirements/M01-workloads-and-traceability.md), [runtime evidence](validation/M01-reference-runtime.md).

M02 supplements: [ADRs](architecture/decisions.md), [failure scenarios](architecture/M02-failure-scenarios.md), [runtime evidence](validation/M02-contract-runtime.md).

M03 supplements: [storage mapping and reconciliation](data-model/M03-storage-mapping.md), [contract tests](tests/test_m03_contract.py), [synthetic fixtures](tests/m03-synthetic-records.json), [test dependencies](tests/requirements-m03.txt).
