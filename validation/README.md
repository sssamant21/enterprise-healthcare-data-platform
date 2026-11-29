# Validation evidence

2026-11-28 — Initialization: GitHub repository metadata returned read/write permissions; root contents reported an empty repository; initial README commit succeeded (755fa9c7e4384fd1974015a807961a49c3cefe70). No application, infrastructure, clinical, compliance or performance tests run.

For each test record milestone, revision, environment, synthetic fixture version, command, expected and actual result, timestamp, evidence location, reviewer and limitations. Separate static review, isolated runtime evidence, and independent production acceptance. Never fabricate evidence.

2026-11-28 — [M01 reference runtime](M01-reference-runtime.md): 2/2 tests passed; platform acceptance pending.

2026-11-28 — [M02 contract runtime](M02-contract-runtime.md): 5/5 local tests passed; all ten integration scenarios remain open.

2026-11-29 — M03 static review: format-checker availability regression added (4c81ab124037e1d9593f276c1093a5bbf5a5ac25); dependency declaration added (11be0f11d5afb161efd5070f7f0122cf92caf5e2). Eight test methods now present; no full suite execution recorded. Reproduce in an isolated checkout with `python -m pip install -r tests/requirements-m03.txt` followed by `python -m unittest discover -s tests -p test_m03_contract.py -v`. Record revision, Python and dependency versions and actual output before closure.

2026-11-29 — M03 source-only hardening (5dd90ee5398bb59bf9ef88166b1882b3ff4594c9): validator initialization now fails closed if required date/time checks are unavailable or accept invalid calendar dates. Added patient tombstone-before-parent regression covering stale replay, unauthorized resurrection and dependent suppression. Nine test methods present; execution pending. No runtime pass or integration acceptance claimed.
