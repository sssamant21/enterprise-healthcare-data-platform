# Architecture decision records
All decisions proposed; review by business, data, application, security and DBRE owners required.

| ADR | Decision | Alternatives / tradeoff | Revisit trigger |
|---|---|---|---|
| 001 | Snowflake clinical authority; PostgreSQL platform transaction authority | One database for all workloads rejected: differing consistency and serving needs; integration complexity accepted | ownership conflict or unmet consistency |
| 002 | Kafka durable change distribution with outbox/ledger and idempotent consumers | synchronous dual writes rejected: partial failures; eventual consistency accepted | measured lag or replay failure |
| 003 | MongoDB two-year serving window, S3 historical projection | all-history MongoDB increases cost; archive latency accepted | historical read SLO or growth |
| 004 | Elasticsearch selective derived search only | full canonical copy increases maintenance; federation POC not baseline | search recall or cost failure |
| 005 | Redis nonauthoritative cache with authorization and invalidation | no cache simpler but higher read load | stale data or low hit rate |
| 006 | Shared contracts, variable tenant placement | one cluster per tenant costly; pooling requires isolation proof | noisy neighbor, contract or security failure |
| 007 | Private networking, multi-AZ, fenced regional recovery | active-active writes rejected until conflict model proven | approved RPO/RTO unmet |
| 008 | Explicit deletion ledger and legal hold policy | TTL-only deletion rejected: historical updates and restore resurrection | retention or privacy policy changes |

| 009 | Patient deletion suppresses dependent serving records; retain tenant-scoped child tombstones even before parent arrival | Rejecting early tombstones risks resurrection; suppression is not physical erasure. Restoration requires a separately authorized workflow; preserve legal holds and reconcile all projections | deletion propagation failure, identity merge or approved restoration |

References for subsequent version/edition verification: [PostgreSQL 18](https://www.postgresql.org/docs/18/), [AWS RDS](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/Welcome.html), [AWS S3](https://docs.aws.amazon.com/AmazonS3/latest/userguide/Welcome.html), [AWS MSK](https://docs.aws.amazon.com/msk/latest/developerguide/what-is-msk.html), [Snowflake](https://docs.snowflake.com/), [Atlas](https://www.mongodb.com/docs/atlas/), [FHIR R4](https://hl7.org/fhir/R4/). Links are reference pointers, not verified feature availability in this run.
