import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from harry_core.memory import MemoryStore, SecretRejected


class FakeClock:
    def __init__(self, start=1000.0):
        self.now = start

    def __call__(self):
        return self.now


class MemoryStoreTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.clock = FakeClock()
        self.store = MemoryStore(Path(self.tmp.name) / "memory.sqlite3", clock=self.clock)
        self.addCleanup(self.store.close)

    def test_remember_and_get(self):
        mid = self.store.remember("Preferred language is Telugu and English", kind="preference", source="admin")
        item = self.store.get(mid)
        self.assertEqual(item["text"], "Preferred language is Telugu and English")
        self.assertEqual(item["kind"], "preference")
        self.assertEqual(item["source"], "admin")
        self.assertEqual(item["confidence"], 1.0)

    def test_search_ranks_by_overlap_and_returns_provenance(self):
        self.store.remember("Project CADAM uses Fusion 360 and CAD models", tags=["cadam"], source="profile")
        self.store.remember("Favorite color is blue")
        hits = self.store.search("CADAM models")
        self.assertEqual(len(hits), 1)
        self.assertIn("CADAM", hits[0]["text"])
        self.assertEqual(hits[0]["source"], "profile")
        self.assertIn("cadam", hits[0]["tags"][0])

    def test_correct_updates_text_and_timestamp(self):
        mid = self.store.remember("Meeting at 5 PM")
        self.clock.now += 10
        self.assertTrue(self.store.correct(mid, text="Meeting at 6 PM"))
        item = self.store.get(mid)
        self.assertEqual(item["text"], "Meeting at 6 PM")
        self.assertEqual(item["updated_at"], 1010.0)

    def test_forget_by_id_and_by_text(self):
        a = self.store.remember("Temporary note alpha")
        b = self.store.remember("Temporary note beta")
        self.assertTrue(self.store.forget(a))
        self.assertFalse(self.store.forget(a))
        removed = self.store.forget_matching("beta")
        self.assertEqual(removed, 1)
        self.assertIsNone(self.store.get(b))

    def test_expiry_removes_old_items(self):
        self.store.remember("Short lived", ttl_seconds=60)
        self.store.remember("Long lived")
        self.clock.now += 61
        self.assertEqual(self.store.purge_expired(), 1)
        remaining = self.store.list_all()
        self.assertEqual([r["text"] for r in remaining], ["Long lived"])

    def test_secrets_are_rejected(self):
        with self.assertRaises(SecretRejected):
            self.store.remember("api_key=MYSUPERSECRET123")
        with self.assertRaises(SecretRejected):
            self.store.remember("password: hunter2")
        self.assertEqual(self.store.stats()["memories"], 0)

    def test_invalid_kind_and_confidence(self):
        with self.assertRaises(ValueError):
            self.store.remember("x", kind="unknown")
        with self.assertRaises(ValueError):
            self.store.remember("x", confidence=2.0)
        with self.assertRaises(ValueError):
            self.store.remember("   ")

    def test_turn_history_round_trip(self):
        self.store.add_turn("user", "hello")
        self.store.add_turn("assistant", "hi there")
        turns = self.store.recent_turns(10)
        self.assertEqual([t["role"] for t in turns], ["user", "assistant"])
        self.assertEqual(turns[0]["text"], "hello")
        self.store.add_turn("system", "note")
        with self.assertRaises(ValueError):
            self.store.add_turn("hacker", "x")

    def test_persistence_across_instances(self):
        path = Path(self.tmp.name) / "persist.sqlite3"
        first = MemoryStore(path)
        first.remember("Persist me")
        first.close()
        second = MemoryStore(path)
        self.assertEqual(len(second.list_all()), 1)
        second.close()


if __name__ == "__main__":
    unittest.main()
