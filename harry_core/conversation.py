"""Conversation engine: memory context, provider call with honest fallback."""

from __future__ import annotations

from .llm import ChatProvider, ProviderError
from .memory import MemoryStore

SYSTEM_PROMPT = (
    "You are HARRY, a private personal AI assistant for the administrator. "
    "Be accurate, calm and brief. Use the approved memory context only when it "
    "is relevant. If you are unsure, say so. Do not invent facts. Reply in the "
    "language the user writes in, including Telugu and English code-switching."
)

FALLBACK_REPLY = (
    "The language model is not reachable right now, so I cannot answer this. "
    "Your message was saved. Check that the local model service is running."
)

REMEMBER_PREFIXES = ("remember that ", "/remember ", "remember: ")
FORGET_PREFIXES = ("forget that ", "/forget ", "forget: ")


class ConversationEngine:
    def __init__(
        self,
        provider: ChatProvider,
        memory: MemoryStore,
        system_prompt: str = SYSTEM_PROMPT,
        max_memories: int = 5,
        max_turns: int = 8,
        actor: str = "administrator",
    ):
        self.provider = provider
        self.memory = memory
        self.system_prompt = system_prompt
        self.max_memories = int(max_memories)
        self.max_turns = int(max_turns)
        self.actor = actor

    def _starts(self, text: str, prefixes: tuple[str, ...]) -> str | None:
        low = text.strip()
        for prefix in prefixes:
            if low.lower().startswith(prefix):
                return low[len(prefix):].strip()
        return None

    def handle(self, text: str) -> str:
        message = str(text or "").strip()
        if not message:
            return ""

        remembered = self._starts(message, REMEMBER_PREFIXES)
        if remembered is not None:
            if not remembered:
                return "Nothing to remember. Give me the text after 'remember that'."
            try:
                self.memory.remember(remembered, source=f"{self.actor}:conversation")
            except Exception as exc:
                return f"I did not save that memory: {exc}"
            return "Saved to memory."

        forgotten = self._starts(message, FORGET_PREFIXES)
        if forgotten is not None:
            if not forgotten:
                return "Nothing to forget. Give me the text after 'forget that'."
            removed = self.memory.forget_matching(forgotten)
            return f"Removed {removed} memory item(s)."

        history = self.memory.recent_turns(self.max_turns)
        self.memory.add_turn("user", message)

        context_items = self.memory.search(message, limit=self.max_memories)
        context_lines = [f"- {item['text']} (source: {item['source']})" for item in context_items]
        system = self.system_prompt
        if context_lines:
            system += "\n\nApproved memory context:\n" + "\n".join(context_lines)

        messages: list[dict[str, str]] = [{"role": "system", "content": system}]
        for turn in history:
            messages.append({"role": turn["role"], "content": turn["text"]})
        messages.append({"role": "user", "content": message})

        try:
            reply = str(self.provider.chat(messages)).strip() or FALLBACK_REPLY
        except ProviderError:
            reply = FALLBACK_REPLY
        except Exception:
            reply = FALLBACK_REPLY

        self.memory.add_turn("assistant", reply)
        return reply

    def remember(self, text: str, **kwargs) -> int:
        return self.memory.remember(text, source=f"{self.actor}:conversation", **kwargs)

    def forget(self, query: str) -> int:
        return self.memory.forget_matching(query)
