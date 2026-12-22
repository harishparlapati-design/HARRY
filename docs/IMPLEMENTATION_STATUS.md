# Implementation status and verification ledger

This file distinguishes planned work from verified implementation. Update only with evidence.

| Area | Current status | Evidence required to mark complete |
|---|---|---|
| HARRY knowledge hub | Repository exists; knowledge files verified | Commit and repository visibility |
| Repository visibility | **HARRY and AI-ASSITANYT are public** (`private: false`). This conflicts with the stated expectation that HARRY is private. | Owner action: change visibility or approve public hosting |
| Public project overview | `site/` and Pages workflow exist on `main`; live URL not checked in this run | Successful Pages workflow and reachable public URL |
| HARRY core v1 (`harry_core/`) | Implemented on branch `harry/core-foundation` (PR #2, draft): safe tool registry, permission policy, audit log with redaction, SQLite memory, Ollama provider with fallback chain, language detection, conversation engine, CLI | Local run 2026-12-22 (Python 3.10.11, Windows): `python -m unittest discover -s tests -p "test_*.py"` -> 44 tests, OK. GitHub Actions run 51033940253 passed: guard job and tests on Python 3.10, 3.11, 3.12. |
| Legacy feature migration | Legacy code lives on AI-ASSITANYT branch `dev` (`harry_core/`, `main.py`, web UI, tests). HARRY core v1 re-implements the safe text foundation; legacy features below are not yet migrated. | Reviewed PRs that port each feature with tests |
| Voice (STT, TTS, wake word, VAD, speaker check) | Not in HARRY. Legacy `dev` has `speech.py`; legacy `main` holds a voice profile and samples in a public repo. | Isolated audio module with tests; no biometric files in Git |
| Task planner and autonomous execution | Not in HARRY. Legacy `dev` has `task_engine.py`, `autonomous_coder.py`, `selfdev.py`. | Ported module with approval gates and tests |
| Authentication and MFA | Requirements documented; not implemented in HARRY. AI-ASSITANYT `dev` has `accounts.py`, `admin.py`. | Source inspection and passing auth/MFA tests |
| GitHub development agent | Not implemented in HARRY | Worker with isolated branch, CI gate and rollback |
| Web application interface | Only static overview site in HARRY. Legacy `dev` has a Flask UI (`ui.py`, `adminui.py`). | App shell with real task and integration status |
| ChatGPT / Freebuff bridge | Specification exists on AI-ASSITANYT PR #14 (draft). Nothing deployed. | End-to-end test with authenticated bridge |
| Supabase integration | Not started; no schema inspected yet | Migration files, RLS tests, connection check |
| Social API integrations | Requirements only; legacy dev Learning Hub has read-only ingestion without OAuth linking. | Official API scopes, consent flow, provider tests |

## Verified legacy security findings (2026-12-22)

- `AI-ASSITANYT` is public. Its `main` branch tracks `hareesh_voice_profile.pkl`, `voice_samples/`, `venv/`, `.venv/`, `__pycache__/` and a Porcupine wake-word file. These blobs stay public in Git history even after later deletion.
- `AI-ASSITANYT` branch `dev` does not contain those paths, but it does not erase the public history.
- `HARRY` is public and has secret scanning disabled. Personal profile data is tracked in `admin/PROFILE.md`.
- Do not rewrite Git history without explicit owner approval.

Do not convert a roadmap item to complete based only on documentation or a successful commit.
