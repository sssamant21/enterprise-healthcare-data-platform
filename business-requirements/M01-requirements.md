# M01 — Business requirements and use cases

Status: draft for review. US healthcare, AWS-oriented, multi-tenant data aggregation and platform-owned transactional workflows. Not a replacement for a certified EHR. P0 foundation; P1 expansion; P2 advanced. Priorities are proposed.

| ID | Capability | Priority | Acceptance scenario |
|---|---|---|---|
| BR-001 | Longitudinal Patient 360 | P0 | Retrieve synthetic recent and historical records with provenance, no duplicate versions |
| BR-002 | EMPI | P0 | Detect duplicate synthetic identities; authorized merge/unmerge is auditable; ambiguous matches require review |
| BR-003 | Tenant isolation | P0 | Cross-tenant reads, writes, searches, cache hits and exports fail closed |
| BR-004 | Interoperability | P0 | Validate agreed FHIR profiles and ingest HL7/EDI fixtures; invalid messages quarantined |
| BR-005 | Historical corrections | P0 | Apply a five-year-old correction with monotonic versioning and reconcile serving projections |
| BR-006 | Keyword/full-text search | P0 | Exact identifiers and phrase search meet agreed relevance and latency; authorization enforced |
| BR-007 | Quality and reconciliation | P0 | Detect missing, duplicated and stale records; safe retry and replay converge |
| BR-008 | Privacy, consent and audit | P0 | Revoked access is enforced, caches invalidated, audit evidence protected |
| BR-009 | Lifecycle | P0 | Legal holds prevent expiry; authorized deletion propagates and is evidenced |
| BR-010 | Resilience | P0 | Restore isolated synthetic environment and measure RPO/RTO |
| BR-011 | Population health and care management | P1 | Reproducible cohorts; transactional care plans emit versioned events |
| BR-012 | Claims and financial analytics | P1 | Reconcile synthetic claims and payments, including corrections |
| BR-013 | Imaging and documents | P1 | Retrieve authorized objects via short-lived access and verify integrity |
| BR-014 | Clinical research and AI | P2 | Use approved de-identified or synthetic data; model outputs independently evaluated |
| BR-015 | Platform transactions | P0 | PostgreSQL atomically commits workflow changes and outbox events; retries do not duplicate transactions |

## Proposed nonfunctional targets (not measured)
Patient 360 availability 99.95%; operational reads p95 ≤100 ms; indexed search p95 ≤300 ms; historical retrieval p95 ≤5 s; synchronization lag ≤5 min; critical RPO ≤5 min and RTO ≤30 min; zero unauthorized cross-tenant access. Scope, traffic assumptions, error budgets and clinical safety impact need stakeholder approval.

## Owners and scope
Business and clinical stakeholders approve workflows and safety; Data Engineering owns canonical models, quality and synchronization; Application Engineering owns transactional services, API access and cache behavior; DBRE/SRE owns infrastructure, reliability and recovery; Security/Privacy/Legal approve access, retention, contracts and compliance. No blanket retention period: two years is a proposed serving window, not a legal deletion policy.

## Open decisions
Confirm tenant count, traffic and concurrency, source contracts, FHIR versions and profiles, identity matching criteria, data residency, retention/hold obligations, consent policy, clinical safety requirements, recovery objectives, cost budgets and licensing. Use synthetic datasets exclusively until formal approval for any real data use outside this project.

## M01 exit gate
Requirements traceability, reviewed workload and threat assumptions, synthetic test scenarios, measurable acceptance criteria, owner sign-off. Documentation alone does not satisfy runtime acceptance.
