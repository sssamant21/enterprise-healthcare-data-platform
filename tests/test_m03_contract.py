"""Synthetic M03 contract tests; install jsonschema[format]==4.23.0."""
import copy
import json
import unittest
from pathlib import Path
from jsonschema import Draft202012Validator, FormatChecker
from referencing import Registry, Resource

ROOT = Path(__file__).resolve().parents[1]
SCHEMAS = ROOT / "data-model" / "schemas"
def load(path):
    return json.loads(path.read_text(encoding="utf-8"))

BASE = "https://example.invalid/schemas/"
envelope = load(SCHEMAS / "record-envelope-v1.schema.json")
domain = load(SCHEMAS / "domain-record-v1.schema.json")
domain["$id"] = BASE + "domain-record-v1.schema.json"
registry = Registry().with_resource(BASE + "record-envelope-v1.schema.json", Resource.from_contents(envelope))
checker = FormatChecker()
for name, invalid in [("date", "2025-02-30"), ("date-time", "2025-02-30T00:00:00Z")]:
    if name not in checker.checkers or checker.conforms(invalid, name):
        raise RuntimeError(f"Required format validation unavailable: {name}")
validator = Draft202012Validator(domain, registry=registry, format_checker=checker)
records = load(ROOT / "tests" / "m03-synthetic-records.json")

def apply(state, record, tenant):
    validator.validate(record)
    if record["tenant_id"] != tenant:
        raise ValueError("tenant mismatch")
    key = (tenant, record["entity_type"], record["entity_id"])
    patient = state.get((tenant, "Patient", record["patient_id"]))
    if record["entity_type"] == "Patient":
        if record["entity_id"] != record["patient_id"]:
            raise ValueError("patient identity mismatch")
    old = state.get(key)
    if old:
        if old["patient_id"] != record["patient_id"]:
            raise ValueError("patient reassignment")
        if record["version"] < old["version"]:
            return "stale"
        if record["version"] == old["version"]:
            if old != record:
                raise ValueError("version conflict")
            return "duplicate"
        if old["operation"] == "DELETE" and record["operation"] == "UPSERT":
            raise ValueError("explicit restoration required")
    if record["operation"] == "UPSERT":
        if record["entity_type"] != "Patient" and (not patient or patient["operation"] != "UPSERT"):
            raise ValueError("missing tenant patient")
        p = record["payload"]
        if record["entity_type"] == "Claim" and p["service_start"] > p["service_end"]:
            raise ValueError("reversed service period")
        if record["entity_type"] == "Document" and not p["object_key"].startswith(tenant + "/"):
            raise ValueError("foreign object prefix")
    state[key] = copy.deepcopy(record)
    return "applied"

def visible(state, tenant):
    """Reference serving filter; not physical deletion or authorization."""
    return [r for (t, _, _), r in state.items()
            if t == tenant and r["operation"] == "UPSERT"
            and state.get((tenant, "Patient", r["patient_id"]), {}).get("operation") == "UPSERT"]

class Contract(unittest.TestCase):
    def test_parent_deletion_suppresses_dependents(self):
        state = {}
        for r in records[:2]:
            apply(state, r, "tenant-a")
        apply(state, records[10], "tenant-b")
        tombstone = dict(records[0], operation="DELETE", version=2)
        del tombstone["payload"]
        apply(state, tombstone, "tenant-a")
        self.assertEqual(visible(state, "tenant-a"), [])
        self.assertEqual(len(visible(state, "tenant-b")), 1)
        with self.assertRaises(ValueError):
            apply(state, dict(records[1], version=2), "tenant-a")

    def test_patient_tombstone_before_parent(self):
        state = {}
        tombstone = dict(records[0], operation="DELETE", version=2)
        del tombstone["payload"]
        self.assertEqual(apply(state, tombstone, "tenant-a"), "applied")
        self.assertEqual(apply(state, records[0], "tenant-a"), "stale")
        with self.assertRaises(ValueError):
            apply(state, dict(records[0], version=3), "tenant-a")
        with self.assertRaises(ValueError):
            apply(state, records[1], "tenant-a")
        self.assertEqual(visible(state, "tenant-a"), [])

    def test_child_tombstone_before_parent(self):
        state = {}
        tombstone = records[-1]
        self.assertEqual(apply(state, tombstone, "tenant-a"), "applied")
        self.assertEqual(apply(state, tombstone, "tenant-a"), "duplicate")
        apply(state, records[0], "tenant-a")
        self.assertEqual(apply(state, records[3], "tenant-a"), "stale")
        with self.assertRaises(ValueError):
            apply(state, dict(records[-2], version=4), "tenant-a")


    def test_required_format_checkers(self):
        # jsonschema silently ignores formats without installed checkers.
        checker = validator.format_checker
        for name, invalid in [("date", "2025-02-30"), ("date-time", "2025-02-30T00:00:00Z")]:
            self.assertIn(name, checker.checkers)
            self.assertFalse(checker.conforms(invalid, name))

    def test_schemas_and_fixtures(self):
        for schema in (envelope, domain):
            Draft202012Validator.check_schema(schema)
        self.assertEqual(len({r["entity_type"] for r in records}), 10)
        for r in records:
            with self.subTest(entity=r["entity_type"], version=r["version"]):
                validator.validate(r)

    def test_invalid_envelopes(self):
        for field, value in [("version", 0), ("effective_at", "2025-02-30T00:00:00Z"), ("tenant_id", ""), ("extra", True)]:
            r = dict(records[0], **{field: value})
            self.assertFalse(validator.is_valid(r), field)
        self.assertFalse(validator.is_valid(dict(records[-1], payload={"value": "1"})))
        r = copy.deepcopy(records[0])
        del r["payload"]["birth_date"]
        self.assertFalse(validator.is_valid(r))

    def test_tenant_and_reference(self):
        state = {}
        apply(state, records[0], "tenant-a")
        with self.assertRaises(ValueError):
            apply(state, records[1], "tenant-b")
        with self.assertRaises(ValueError):
            apply(state, dict(records[1], tenant_id="tenant-b"), "tenant-b")
        apply(state, records[10], "tenant-b")
        self.assertEqual(len(state), 2)

    def test_lifecycle(self):
        state = {}
        for r in records:
            apply(state, r, r["tenant_id"])
        key = ("tenant-a", "Observation", "observation1")
        self.assertEqual(state[key]["operation"], "DELETE")
        self.assertEqual(apply(state, records[3], "tenant-a"), "stale")
        self.assertEqual(apply(state, records[-1], "tenant-a"), "duplicate")
        with self.assertRaises(ValueError):
            apply(state, dict(records[-1], source_record_id="conflict"), "tenant-a")
        with self.assertRaises(ValueError):
            apply(state, dict(records[-2], version=4), "tenant-a")
        self.assertNotIn("payload", state[key])

    def test_semantics(self):
        state = {}
        apply(state, records[0], "tenant-a")
        for entity, field, value in [("Claim", "service_end", "2024-01-01"), ("Document", "object_key", "tenant-b/synthetic/doc1")]:
            r = copy.deepcopy(next(r for r in records if r["entity_type"] == entity))
            r["payload"][field] = value
            with self.assertRaises(ValueError):
                apply(state, r, "tenant-a")

if __name__ == "__main__":
    unittest.main()
