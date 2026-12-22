# AI-ASSITANYT Feature Inventory and HARRY Migration Plan

Date: 2026-12-22

## Decision

Use this repository as the canonical HARRY product/engineering hub. Treat `harishparlapati-design/AI-ASSITANYT` as the legacy working assistant implementation and selectively migrate reusable capabilities into HARRY's modular architecture. Do not blindly copy the legacy repository or its virtual environment.

## Repository facts verified

- `AI-ASSITANYT`: default branch `main`; GitHub currently reports **public** visibility.
- `HARRY`: default branch `main`; GitHub currently reports **public** visibility in the connected account's repository listing. This conflicts with the administrator's understanding that HARRY is private. Verify/correct visibility in GitHub settings before placing private data in it.
- HARRY currently contains product vision, conversation behaviour, security/autonomy, project index, repository integration and skill approval documentation.
- The legacy repository's README is minimal; the feature inventory below comes from direct inspection of `harry.py`, `harry_brain.py`, `wake_word.py`, `train_voice.py` and `record_voice.py`.

## Legacy feature inventory

| Feature | Evidence | HARRY migration |
|---|---|---|
| Voice output | pyttsx3 in `harry.py` | Provider-based TTS adapter with fallback. |
| Speech recognition | Vosk and microphone stream | Pluggable STT, configurable language/model. |
| Wake word | Porcupine in `wake_word.py` | Optional local wake-word service, mic indicator and stop control. |
| Speaker verification | Resemblyzer profile matching; train/record scripts | Optional consent-based local verification only; never replace login/MFA; never commit biometric samples/profiles. |
| Voice activity detection | Silero VAD loaded in `harry.py` | Optional audio pipeline component after tests. |
| LLM conversation | Ollama `llama3` | Model-provider abstraction, timeouts and fallback. |
| Conversation history | JSON history read/write | Approved, user-controlled memory store with retention/deletion. |
| Key/value memory | `memory.json` helpers | Structured, scoped and correctable memory. |
| Memory retrieval | Text matching over conversation history | Bounded relevance retrieval with provenance. |
| Intent detection | Ollama classifier | Typed router with confidence thresholds. |
| Task planning | LLM task decomposition | Durable plans, progress, retries and cancellation. |
| Web search | DuckDuckGo search | Search-provider interface, source links and prompt-injection isolation. |
| Dynamic tools | Imports Python modules from `tools/` | Typed tool registry, manifests, least privilege, sandbox and audit. |
| Desktop app launching | Windows Start Menu lookup and app launch | Allowlisted desktop adapter with visible status and confirmation. |
| YouTube music | pywhatkit | Optional permission-scoped integration. |
| Time and Wikipedia | datetime and wikipedia | Read-only tools with error handling. |
| Usage-based upgrade suggestions | `analyze_usage`, `suggest_upgrade` | Recommendations only; never self-authorize code changes. |
| AI-generated tool creation | `create_tool` writes model output to `tools/` | Do not port directly; replace with isolated branch, tests, review and approval. |
| System shutdown | Voice-confirmed `os.system` call | Do not port direct shell execution; use constrained, audited high-impact actions only. |

## Security and quality findings to address

1. Direct shell execution and dynamic Python imports create command/code execution risk.
2. Model-generated Python is written into the tools folder and may be imported by the running process. This is unsafe and must be replaced.
3. Application names are interpolated into a shell command; use argument-safe allowlisted launching.
4. Speaker similarity is not identity authentication and must never bypass MFA or grant admin rights.
5. JSON memory has no demonstrated encryption, access control, retention, schema migration or safe concurrent writes.
6. Speech/wake-word setup is English-centric; Telugu/English code-switching needs explicit testing.
7. VAD is loaded but its use in the inspected microphone loop is unclear.
8. Public repository search surfaced a committed `venv/` tree and voice-profile/sample-related paths. Audit current files and Git history for secrets, personal data and biometric material before migration. Deleting a file in a later commit does not erase historical blobs.
9. `analyze_usage` reads `command_history.json`, but no writer was found in the inspected files. Verify before relying on this feature.
10. Startup depends on local models and a voice profile; add optional-provider checks and graceful fallback.

## Target HARRY modules

- `harry_core/conversation/`: multilingual conversation and context.
- `harry_core/providers/llm/`: Ollama and other model providers.
- `harry_core/audio/stt/`, `tts/`, `wakeword/`, `vad/`, `verification/`: isolated audio providers.
- `harry_core/memory/`: approved memory, history, retrieval, provenance and retention.
- `harry_core/planning/`: durable task plans and execution state.
- `harry_core/tools/`: typed tool registry, scopes, audit and sandbox.
- `harry_core/integrations/search/`: web search and source handling.
- `harry_core/desktop/`: allowlisted, visible, cancellable desktop actions.
- `harry_core/skills/`: reviewed and versioned skills; importing never executes code.
- `harry_core/self_improvement/`: branch-based proposals, tests, approval, release and rollback.

These are target boundaries, not a claim that all paths already exist.

## Migration order and release gates

1. Inventory the complete legacy tree, branches, PRs, dependencies, licences, tests, deployment and Git history.
2. Scan secrets, personal data, voice profiles/samples, virtual environments and unsafe execution patterns.
3. Establish HARRY adapter interfaces and typed contracts.
4. Migrate text foundations first: model provider, conversation, memory, intent, search, time and knowledge lookup.
5. Migrate task planning and tool registry with permission checks, audit and sandboxing.
6. Migrate TTS, STT, VAD, wake word and optional speaker verification separately.
7. Add desktop control only after allowlists, confirmation, visible feedback and emergency stop are tested.
8. Implement self-improvement as branch -> tests -> review -> administrator approval -> release -> monitor -> rollback.
9. Run unit, integration, security, privacy, performance and end-to-end tests. Use a reviewable PR; do not merge or deploy without explicit release approval.

## Acceptance criteria

- Text chat works if optional audio devices/models are missing.
- Telugu, English and mixed-language regression tests pass.
- Memory is scoped, inspectable, correctable and deletable.
- Each tool declares schema, permissions, timeout, audit event and failure behaviour.
- Imported/generated code cannot execute without isolated review and approval.
- Desktop actions are allowlisted and cancellable; high-impact actions require fresh confirmation.
- No secrets, raw voice samples, biometric profiles or private user data are committed.
- CI evidence and runtime evidence are reported separately.

## Scope

This commit records the feature inventory and migration plan only. It does not copy legacy code, change repository visibility, alter secrets, merge PRs or deploy HARRY.
