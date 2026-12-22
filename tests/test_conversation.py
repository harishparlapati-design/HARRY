import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from harry_core.conversation import FALLBACK_REPLY, ConversationEngine
from harry_core.language import detect_languages, primary_language
from harry_core.llm import FallbackChain, OllamaProvider, ProviderError
from harry_core.memory import MemoryStore


class FakeProvider:
    name = "fake"

    def __init__(self, reply="Hello from fake model", fail=False):
        self.reply = reply
        self.fail = fail
        self.calls = []

    def chat(self, messages):
        self.calls.append(messages)
        if self.fail:
            raise ProviderError("down")
        return self.reply


class ConversationEngineTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.memory = MemoryStore(Path(self.tmp.name) / "memory.sqlite3")
        self.addCleanup(self.memory.close)
        self.provider = FakeProvider()
        self.engine = ConversationEngine(self.provider, self.memory)

    def test_reply_is_returned_and_turns_saved(self):
        reply = self.engine.handle("Hello HARRY")
        self.assertEqual(reply, "Hello from fake model")
        roles = [t["role"] for t in self.memory.recent_turns(10)]
        self.assertEqual(roles, ["user", "assistant"])

    def test_provider_failure_gives_honest_fallback(self):
        engine = ConversationEngine(FakeProvider(fail=True), self.memory)
        reply = engine.handle("Are you there?")
        self.assertEqual(reply, FALLBACK_REPLY)

    def test_remember_and_forget_commands(self):
        self.assertEqual(self.engine.handle("remember that I prefer simple English"), "Saved to memory.")
        self.assertEqual(self.engine.handle("forget that simple English"), "Removed 1 memory item(s).")
        self.assertEqual(self.memory.stats()["memories"], 0)
        self.assertEqual(len(self.provider.calls), 0)

    def test_remember_secret_is_not_saved(self):
        reply = self.engine.handle("remember that my api_key=SECRET123")
        self.assertIn("did not save", reply)
        self.assertEqual(self.memory.stats()["memories"], 0)

    def test_relevant_memory_is_injected_into_prompt(self):
        self.memory.remember("Project CADAM is a prompt to CAD tool", source="admin")
        self.engine.handle("Tell me about CADAM")
        sent = self.provider.calls[0]
        self.assertEqual(sent[0]["role"], "system")
        self.assertIn("Project CADAM", sent[0]["content"])
        self.assertEqual(sent[-1], {"role": "user", "content": "Tell me about CADAM"})

    def test_history_is_sent_to_provider_once(self):
        self.engine.handle("first message")
        self.engine.handle("second message")
        sent = self.provider.calls[1]
        contents = [(m["role"], m["content"]) for m in sent[1:]]
        self.assertEqual(
            contents,
            [
                ("user", "first message"),
                ("assistant", "Hello from fake model"),
                ("user", "second message"),
            ],
        )

    def test_empty_message(self):
        self.assertEqual(self.engine.handle("   "), "")


class LanguageTests(unittest.TestCase):
    def test_detection(self):
        self.assertEqual(detect_languages("Hello HARRY"), ["en"])
        self.assertEqual(detect_languages("నమస్తే HARRY"), ["te", "en"])
        self.assertEqual(detect_languages("नमस्ते"), ["hi"])
        self.assertEqual(detect_languages("12345"), [])
        self.assertEqual(primary_language("నమస్తే HARRY"), "te")


class ProviderTests(unittest.TestCase):
    def test_ollama_provider_parses_reply(self):
        seen = {}

        def transport(url, payload, timeout):
            seen["url"] = url
            seen["payload"] = payload
            return {"message": {"content": "  hi from ollama  "}}

        provider = OllamaProvider("http://127.0.0.1:11434", "test-model", 5.0, transport=transport)
        reply = provider.chat([{"role": "user", "content": "hi"}])
        self.assertEqual(reply, "hi from ollama")
        self.assertEqual(seen["url"], "http://127.0.0.1:11434/api/chat")
        self.assertEqual(seen["payload"]["model"], "test-model")
        self.assertFalse(seen["payload"]["stream"])

    def test_ollama_provider_error_on_empty(self):
        provider = OllamaProvider(transport=lambda u, p, t: {"message": {"content": ""}})
        with self.assertRaises(ProviderError):
            provider.chat([])

    def test_fallback_chain_uses_second_provider(self):
        chain = FallbackChain([FakeProvider(fail=True), FakeProvider("backup reply")])
        self.assertEqual(chain.chat([{"role": "user", "content": "hi"}]), "backup reply")
        self.assertEqual(len(chain.errors), 1)

    def test_fallback_chain_raises_when_all_fail(self):
        chain = FallbackChain([FakeProvider(fail=True), FakeProvider(fail=True)])
        with self.assertRaises(ProviderError):
            chain.chat([])

    def test_chain_needs_a_provider(self):
        with self.assertRaises(ValueError):
            FallbackChain([])


if __name__ == "__main__":
    unittest.main()
