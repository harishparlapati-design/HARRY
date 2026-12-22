import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from harry_core.audit import AuditLog, contains_secret, redact
from harry_core.security import PermissionDenied, PermissionPolicy


class PermissionPolicyTests(unittest.TestCase):
    def test_default_policy_allows_read_tools(self):
        policy = PermissionPolicy()
        policy.check("time.read", "read")
        policy.check("network.read", "read")
        policy.check("memory.write", "write")

    def test_ungranted_permission_is_denied(self):
        policy = PermissionPolicy()
        with self.assertRaises(PermissionDenied):
            policy.check("apps.launch", "control")

    def test_control_risk_needs_explicit_allow(self):
        policy = PermissionPolicy(granted={"apps.launch"})
        with self.assertRaises(PermissionDenied):
            policy.check("apps.launch", "control")
        policy.allow_control = True
        policy.check("apps.launch", "control")

    def test_revoke_removes_permission(self):
        policy = PermissionPolicy()
        self.assertTrue(policy.is_granted("time.read"))
        policy.revoke("time.read")
        with self.assertRaises(PermissionDenied):
            policy.check("time.read", "read")

    def test_unknown_risk_is_rejected(self):
        with self.assertRaises(ValueError):
            PermissionPolicy().check("time.read", "danger")


class AuditRedactionTests(unittest.TestCase):
    def test_secret_detection(self):
        self.assertTrue(contains_secret("password=hello123"))
        self.assertTrue(contains_secret("token: abcdef"))
        self.assertTrue(contains_secret("sk-abcdefghijklmnop"))
        self.assertFalse(contains_secret("the weather is nice"))

    def test_redact_hides_secret_value(self):
        hidden = redact("api_key=SUPERSECRETVALUE")
        self.assertNotIn("SUPERSECRETVALUE", hidden)
        self.assertIn("[REDACTED]", hidden)

    def test_audit_writes_json_lines_and_redacts(self):
        with tempfile.TemporaryDirectory() as tmp:
            log = AuditLog(Path(tmp) / "audit.jsonl")
            log.write("tool_call", actor="tester", args={"password": "hunter2"}, note="token=abc123")
            text = (Path(tmp) / "audit.jsonl").read_text(encoding="utf-8")
            self.assertNotIn("hunter2", text)
            self.assertNotIn("abc123", text)
            records = log.read()
            self.assertEqual(len(records), 1)
            self.assertEqual(records[0]["event"], "tool_call")
            self.assertEqual(records[0]["actor"], "tester")


if __name__ == "__main__":
    unittest.main()
