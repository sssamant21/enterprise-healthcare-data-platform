# Synthetic reference model only; not an authorization or production CDC implementation.
import json
from pathlib import Path
import unittest

def apply(state, event):
    key = (event["tenant"], event["id"])
    prior = state.get(key)
    if prior is None or event["version"] > prior["version"]:
        state[key] = dict(event)
    elif event["version"] == prior["version"] and event != prior:
        raise ValueError("conflicting equal version")

def visible(state, authorized_tenant, record_id):
    row = state.get((authorized_tenant, record_id))
    return row if row and row["operation"] != "delete" else None

class ReferenceTests(unittest.TestCase):
    def test_correction_replay_and_delete(self):
        fixture = Path(__file__).with_name("m01-events.json")
        events = json.loads(fixture.read_text(encoding="utf-8"))["events"]
        state = {}
        for event in events[:4]:
            apply(state, event)
        self.assertEqual(visible(state, "A", "demo-1")["version"], 2)
        self.assertEqual(visible(state, "B", "demo-1")["version"], 1)
        for event in events[4:]:
            apply(state, event)
        self.assertIsNone(visible(state, "A", "demo-1"))
        self.assertEqual(visible(state, "B", "demo-1")["version"], 1)
        self.assertEqual(state[("A", "demo-1")]["version"], 3)
        self.assertIsNone(visible(state, "C", "demo-1"))

    def test_equal_version_conflict(self):
        state = {}
        event = {"tenant": "A", "id": "x", "version": 1, "operation": "upsert"}
        apply(state, event)
        apply(state, event)
        with self.assertRaises(ValueError):
            apply(state, dict(event, operation="delete"))

if __name__ == "__main__":
    unittest.main()
