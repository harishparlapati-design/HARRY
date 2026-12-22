"""Command-line entry point for the HARRY core.

Usage:
    python -m harry_core --check          Show tools, model config and memory stats.
    python -m harry_core --once "hello"   Send one message and exit.
    python -m harry_core                  Start the text chat loop.
"""

from __future__ import annotations

import argparse

from . import __version__
from .audit import AuditLog
from .builtin_tools import register_builtins
from .config import Settings
from .conversation import ConversationEngine
from .llm import FallbackChain, OllamaProvider
from .memory import MemoryStore
from .security import PermissionPolicy
from .tools import ToolRegistry


def build_runtime(settings: Settings | None = None):
    settings = settings or Settings()
    settings.ensure_dirs()
    audit = AuditLog(settings.audit_log_path)
    memory = MemoryStore(settings.memory_db_path)
    policy = PermissionPolicy()
    tools = register_builtins(ToolRegistry(policy, audit))
    provider = FallbackChain(
        [OllamaProvider(settings.ollama_host, settings.ollama_model, settings.request_timeout)]
    )
    engine = ConversationEngine(provider, memory)
    return settings, memory, tools, engine


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="harry", description="HARRY personal assistant core")
    parser.add_argument("--check", action="store_true", help="show configuration and exit")
    parser.add_argument("--once", metavar="TEXT", help="handle one message and exit")
    args = parser.parse_args(argv)

    settings, memory, tools, engine = build_runtime()

    if args.check:
        print(f"HARRY core {__version__}")
        print(f"data dir: {settings.data_dir}")
        print(f"model: {settings.ollama_model} at {settings.ollama_host}")
        print("tools: " + ", ".join(tools.names()))
        print("memory: " + str(memory.stats()))
        return 0

    if args.once:
        print(engine.handle(args.once))
        return 0

    print("HARRY text chat. Commands: /remember <text>, /forget <text>, /memories, /tools, /quit")
    while True:
        try:
            line = input("You: ").strip()
        except (EOFError, KeyboardInterrupt):
            print()
            break
        if not line:
            continue
        if line in ("/quit", "/exit", "quit", "exit"):
            break
        if line == "/memories":
            items = memory.list_all()
            if not items:
                print("No memories stored.")
            for item in items:
                print(f"[{item['id']}] ({item['kind']}) {item['text']}")
            continue
        if line == "/tools":
            for tool in tools.catalog():
                print(f"- {tool['name']} [{tool['risk']}]: {tool['description']}")
            continue
        print("HARRY:", engine.handle(line))
    memory.close()
    return 0
