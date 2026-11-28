# M01 reference-model runtime evidence

Date: 2026-11-28. Isolated local Linux container, Python 3.13.5, standard library only. No network or external databases used by tests. Reconstructed fetched UTF-8 files and verified exact Git blob hashes using `git hash-object` before execution.

- tests/test_m01_reference.py: `2b49e7a9a7d9988e3cc32cd71979374fc2b049fa`
- tests/m01-events.json: `b1012ac3e3f9eb4461e658df44cae6892d76be54`

Reproduce from repository root: `python -m unittest discover -s tests -p test_m01_reference.py -v`. Actual command from isolated directory containing both files: `python -m unittest -v test_m01_reference`.

```text
Python 3.13.5
test_correction_replay_and_delete (test_m01_reference.ReferenceTests.test_correction_replay_and_delete) ... ok
test_equal_version_conflict (test_m01_reference.ReferenceTests.test_equal_version_conflict) ... ok

----------------------------------------------------------------------
Ran 2 tests in 0.000s

OK
```

Expected: both tests pass. Actual: both passed. Evidence covers historical correction, stale replay, equal-version duplicate/conflict, logical tombstone and tenant-keyed lookup only. Partial coverage of T03/T05/T07/T09, not full acceptance of any distributed or security control. No authentication, legal hold, physical erasure, PostgreSQL outbox, consent, performance or recovery tested. Independent reviewer and stakeholder sign-off pending. M01 engineering draft can advance to M02 under documented assumptions; all 15 acceptance scenarios remain open at platform level.
