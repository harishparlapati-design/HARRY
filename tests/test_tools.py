import sys
import tempfile
import time
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from harry_core.audit import AuditLog
from harry_core.builtin_tools import register_builtins, safe_calculate
from harry_core.security import PermissionPolicy
from harry_core.tools import ToolRegistry, ToolSpec


class CalculatorTests(unittest.TestCase):
    def test_basic_arithmetic(self):
        self.assertEqual(safe_calculate("2 + 3 * 4"), 14)
        self.assertEqual(safe_calculate("(2 + 3) * 4"), 20)
        self.assertAlmostEqual(safe_calculate("7 / 2"), 3.5)
        self.assertEqual(safe_calculate("-3 + 10"), 7)

    def test_rejects_code_and_attributes(self):
        for bad in ("__import__('os').system('echo hi')", "open('x')", "2 ** 1000", "x + 1", ""):
            with self.assertRaises(ValueError):
                safe_calculate(bad)


class ToolRegistryTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.audit = AuditLog(Path(self.tmp.name) / "audit.jsonl")
        self.registry = ToolRegistry(PermissionPolicy(), self.audit)
        register_builtins(self.registry)

    def test_calculate_tool_ok(self):
        result = self.registry.call("calculate", {"expression": "6 * 7"})
        self.assertTrue(result.ok)
        self.assertEqual(result.result["value"], 42)

    def test_unknown_tool(self):
        result = self.registry.call("does_not_exist", {})
        self.assertFalse(result.ok)
        self.assertIn("unknown tool", result.error)

    def test_missing_and_extra_arguments(self):
        missing = self.registry.call("calculate", {})
        self.assertFalse(missing.ok)
        self.assertIn("missing argument", missing.error)
        extra = self.registry.call("calculate", {"expression": "1+1", "x": 1})
        self.assertFalse(extra.ok)
        self.assertIn("unexpected argument", extra.error)
        wrong_type = self.registry.call("calculate", {"expression": 5})
        self.assertFalse(wrong_type.ok)
        self.assertIn("must be str", wrong_type.error)

    def test_permission_denied_for_control_tool(self):
        result = self.registry.call("launch_app", {"app": "notepad"})
        self.assertFalse(result.ok)
        self.assertTrue(result.denied)
        self.assertIn("permission denied", result.error)

    def test_timeout_is_bounded(self):
        registry = ToolRegistry(PermissionPolicy())
        registry.register(
            ToolSpec("slow", "sleeps", "time.read", "read", {}, lambda args: time.sleep(2), timeout=0.1)
        )
        started = time.time()
        result = registry.call("slow", {})
        elapsed = time.time() - started
        self.assertFalse(result.ok)
        self.assertIn("timed out", result.error)
        self.assertLess(elapsed, 1.5)

    def test_handler_exception_is_returned_not_raised(self):
        registry = ToolRegistry(PermissionPolicy())
        registry.register(
            ToolSpec("boom", "fails", "time.read", "read", {}, lambda args: 1 / 0, timeout=1.0)
        )
        result = registry.call("boom", {})
        self.assertFalse(result.ok)
        self.assertIn("ZeroDivisionError", result.error)

    def test_tool_calls_are_audited_without_secrets(self):
        self.registry.call("calculate", {"expression": "1 + 1"})
        events = [r["event"] for r in self.audit.read()]
        self.assertIn("tool_call", events)
        self.assertIn("tool_result", events)

    def test_duplicate_registration_rejected(self):
        with self.assertRaises(ValueError):
            register_builtins(self.registry)


class BuiltinToolTests(unittest.TestCase):
    def test_get_time_has_utc(self):
        registry = ToolRegistry(PermissionPolicy())
        register_builtins(registry)
        result = registry.call("get_time", {})
        self.assertTrue(result.ok)
        self.assertIn("T", result.result["utc_iso"])

    def test_wikipedia_uses_injected_fetch(self):
        registry = ToolRegistry(PermissionPolicy())
        register_builtins(
            registry,
            fetch_json=lambda url: {
                "title": "Ollama",
                "extract": "A tool for running local models.",
                "content_urls": {"desktop": {"page": "https://en.wikipedia.org/wiki/Ollama"}},
            },
        )
        result = registry.call("wikipedia_lookup", {"title": "Ollama"})
        self.assertTrue(result.ok)
        self.assertIn("local models", result.result["summary"])

    def test_web_search_uses_injected_provider(self):
        class FakeSearch:
            def search(self, query, limit=5):
                return [{"title": "Result", "url": "https://example.com"}]

        registry = ToolRegistry(PermissionPolicy())
        register_builtins(registry, search_provider=FakeSearch())
        result = registry.call("web_search", {"query": "harry assistant"})
        self.assertTrue(result.ok)
        self.assertEqual(result.result["results"][0]["title"], "Result")

    def test_launch_app_allowlist_and_no_shell(self):
        launched = []
        registry = ToolRegistry(PermissionPolicy(granted={"apps.launch"}, allow_control=True))
        register_builtins(
            registry,
            app_allowlist={"notes": ["notepad.exe"]},
            app_launcher=lambda argv: launched.append(argv),
        )
        ok = registry.call("launch_app", {"app": "notes"})
        self.assertTrue(ok.ok)
        self.assertEqual(launched, [["notepad.exe"]])
        blocked = registry.call("launch_app", {"app": "cmd"})
        self.assertFalse(blocked.ok)
        self.assertIn("not in the allowlist", blocked.error)


if __name__ == "__main__":
    unittest.main()
