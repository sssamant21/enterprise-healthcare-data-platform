# M02 — Local contract runtime evidence

Date: 2026-11-28 (run context). Environment: isolated local container, Node.js v22.16.0, Git 2.47.3. No cloud resources or network service calls during execution.

Source: tests/test_m02_contract.cjs, Git blob b50074cb0a7473ef2f301864d4109d30df704361. Reconstructed fetched UTF-8 source at /tmp/m02-check/test.cjs; git hash-object matched the remote blob exactly before execution.

Command: node --test /tmp/m02-check/test.cjs

Actual TAP summary: tests 5, pass 5, fail 0, cancelled 0, skipped 0, todo 0, duration_ms 97.413421; exit 0.

| Scenario | Expected | Actual |
|---|---|---|
| AV-08 | Tenant/consent policy gates reject tested unauthorized inputs | Pass |
| AV-09 | Known or unknown hold blocks purge | Pass |
| AV-10 | All four recovery flags required | Pass |
| AV-05 | Search failure isolated in route model | Pass |
| AV-06 | Cache bypass rejected at modeled limit | Pass |

Limitations: pure policy model, not actual authentication, concurrency admission, legal-hold storage enforcement, fencing, or distributed recovery. AV-01–04 and AV-07 have design scenarios only; all ten require integration acceptance. Malformed input handling and trusted context construction must be specified in service implementations. No measured RPO/RTO, compliance or production acceptance. Independent reviewer pending.

Reproduce from repository root: node --test tests/test_m02_contract.cjs (Node 22+). Verify source hash first.
