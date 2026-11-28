# M02 — Enterprise reference architecture
Status: proposed engineering design; no deployment or vendor certification. Traceability: BR-001–015 in [M01](../business-requirements/M01-requirements.md).

## Logical topology
```mermaid
flowchart LR
  Client --> Ingress
  Ingress --> RawS3
  RawS3 --> Normalize
  Normalize --> Snowflake
  Snowflake --> Publisher
  App --> API
  API --> PostgreSQL
  PostgreSQL --> Outbox
  Outbox --> Kafka
  Publisher --> Kafka
  Kafka --> MongoDB
  Kafka --> Search
  Kafka --> ArchiveS3
  Kafka --> Invalidate
  Invalidate --> Redis
  API --> MongoDB
  API --> Search
  API --> Redis
  API --> ArchiveS3
```
Arrows indicate logical interactions, not unrestricted network paths. API authorization precedes every read including cache and object retrieval. Analytics access uses separately governed Snowflake roles. Original S3 objects are evidence of receipt, not canonical clinical truth. No direct client access to databases.

## Authority and write contracts
| Domain | Sole authoritative writer | Projection |
|---|---|---|
| Client clinical history | Snowflake canonical merge pipeline | MongoDB, S3 structured archive, selective search |
| Platform workflows, identity decisions, consent | PostgreSQL transaction service | Governed events and analytics |
| Original files/media | S3 controlled ingestion service | Metadata and authorized retrieval pointers |
| Search/cache | None; derived only | Elasticsearch/Redis |
Kafka transports events, not business authority. Never dual-write from API to two stores. PostgreSQL writes business row and outbox atomically; Snowflake commits canonical change and durable publication ledger together, then publisher retries until acknowledged. Consumers deduplicate and persist version checkpoints with local effects; cross-store atomicity is not assumed. Reconcile against authoritative versions.

## AWS physical deployment proposal
One approved US primary region, three availability zones where supported; separate production/nonproduction and security/logging accounts. Public ingress only through authenticated gateway/WAF; application and worker subnets private, database subnets isolated. RDS PostgreSQL Multi-AZ, MSK across three AZs, private S3 endpoints and KMS keys; managed Snowflake, Atlas, Redis Enterprise and Elastic connectivity via supported private endpoints or approved private networking, subject to region, edition and contract checks. No public database endpoints. Explicit egress allowlists, service identities, TLS, secret rotation, centralized audit, backup vault and restore drills. Secondary US region selected after residency and RPO review; asynchronous replication does not guarantee zero data loss. Failover requires fencing and verified single writer. No resources provisioned.

## Tenant placement
Small <10 TB: pooled infrastructure only if security and noisy-neighbor tests pass. Medium 10–<50 TB: pooled or dedicated by workload. Large 50–100 TB: evaluate dedicated MongoDB and search resources. Enterprise >100 TB: dedicated capacity and isolation review. All tiers share contracts, not necessarily infrastructure. Tenant identity comes from verified authorization context; tenant-scoped keys, policies, queues, quotas, encryption and audit. Dedicated placement is not a substitute for authorization. Size using peak QPS/TPS, working set, ingest burst, update rate, concurrency, retention and recovery throughput.

## Lifecycle and failure behavior
Two years is a serving window, not a deletion policy. Route by clinical event date; historical correction updates canonical version and historical projection, and refreshes any recent metadata/search/cache. Use immutable versioned archive objects and atomically publish manifest pointers; retain old objects only under approved policy. Late arrivals, replay and deletions use versioned tombstones and durable checkpoints. Legal hold and retention decisions precede destructive actions. Restore into quarantine, replay deletion ledger and reconcile before serving. Consent revocation fails closed even if a cache or search index is stale. Outage: stop affected publication/consumption safely, alert on lag, replay from checkpoint, compare counts and version/hash samples, then resume after authorization and consistency checks. Never silently substitute stale data for clinical decisions.

## Acceptance gates
Validate network deny paths, cross-tenant negative tests, outbox crash/replay, historical correction and deletion across projections, consent revocation, recovery/fencing, measured RPO/RTO, and workload-specific latency/cost. Independent security, clinical, privacy and DBRE review required. M01 proposed targets are not measured SLAs. See [decisions](decisions.md).
