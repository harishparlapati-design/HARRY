# HARRY — Personal AI Assistant

HARRY is the main, local-first personal AI assistant repository. It combines the HARRY product vision, approved knowledge and security rules with the runnable assistant application.

## Repository roles

- **HARRY** is the permanent main repository and the place to develop, test, run and release the assistant.
- **AI-ASSITANYT** is retained as the source/backup repository during migration. New development should target HARRY after the migration is reviewed.
- Existing HARRY documentation, projects, security policies, website and admin files are preserved.

## Start here

1. [Core vision](docs/CORE_VISION.md)
2. [Conversation behaviour](docs/CONVERSATION_BEHAVIOUR.md)
3. [Security and autonomy policy](security/SECURITY_AND_AUTONOMY.md)
4. [Project index](projects/PROJECT_INDEX.md)
5. [Repository integration plan](engineering/REPOSITORY_INTEGRATION.md)
6. [Application architecture](docs/ARCHITECTURE.md)
7. [Implementation and verification status](docs/IMPLEMENTATION_STATUS.md)
8. [Windows local run guide](docs/LOCAL_RUN_WINDOWS.md)

## What is included in the assistant application

HARRY main now includes the runnable application source imported from `AI-ASSITANYT` branch `dev` (source commit `b10775195a5d20c236d96ba81ee47228f805deda`). It includes the `main.py` launcher, the `harry_core/` application package, local tools, tests, Windows build/installer sources, mobile scaffolding, deployment templates and application documentation.

The application includes conversation and memory, model routing, task planning/execution, tool permissions and audit logging, the local web dashboard, diagnostics, scheduling, document generation, research, vision/screen helpers, voice modules, and the approval-gated self-development components present on that source branch.

A source file being present does not by itself prove that every feature works on this PC. See [the implementation status ledger](docs/IMPLEMENTATION_STATUS.md) and [test results](docs/TEST_RESULTS.md). Some newer features remain in unmerged source-repository pull requests and are not silently treated as complete.

## Run HARRY on Windows

Use Python 3.10 or newer. From the HARRY repository root:

```powershell
py -3.10 -m venv .venv
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements-local.txt
if (!(Test-Path config.json)) { Copy-Item config.example.json config.json }
python main.py --check
python main.py
```

The dashboard is expected at `http://127.0.0.1:8765`. The default assistant model provider is local Ollama. Install/start Ollama and pull the models named in `config.json` if you want local model-powered responses. HARRY can report a clear provider-unavailable fallback if no model is running.

Useful launch modes:

- `python main.py` — console chat plus local dashboard.
- `python main.py --text` — console chat only.
- `python main.py --ui` — dashboard only.
- `python main.py --check` — diagnostics without starting the chat.
- `python main.py --voice` — voice mode; install the optional voice dependencies and local speech model first.

The smaller `requirements-local.txt` supports the local text/dashboard and common desktop/document tools without forcing the large optional speech/biometric ML stack. For optional voice packages, see `requirements.txt`. Do not add personal voice recordings, speaker profiles, API keys, passwords, or local runtime data to Git.

See [Windows setup details](docs/LOCAL_RUN_WINDOWS.md).

## Project structure

- `harry_core/` — assistant engine, UI, memory, tools, planning, security, voice and other application modules.
- `tools/` — legacy-compatible tools loaded by the assistant.
- `tests/` — deterministic subsystem, security, integration and smoke tests.
- `docs/` — application architecture, audit, autonomy, performance, test results and setup guides.
- `admin/`, `security/`, `skills/`, `projects/` — HARRY's approved knowledge, governance and project context.
- `site/` — HARRY project website source.
- `deploy/`, `installer/`, `build/` — deployment and Windows packaging source.

## Migration and privacy boundaries

The migration into HARRY main imports source code and text assets, not the source repository's virtual environments, caches, compiled files, voice recordings, trained speaker profile, local configuration, credentials, or Vosk model submodule. The custom wake-word model is also kept out of Git and must be installed locally if that mode is used.

The source branch's open pull requests (including the Learning Hub/social connectors, secure tunnel runner, attachment analysis, Freebuff MCP, ChatGPT bridge and tenant-isolation work) require separate review and CI/runtime validation before their changes are added.

**Repository visibility warning:** GitHub currently reports this HARRY repository as public. Do not store private profile information, secrets, voice data or other personal runtime data in it. Change repository visibility to private before using it as a private personal-data store.

## Truthfulness and safety

Specifications are not proof of implementation. Report a feature as working only after its code, tests and required local runtime have been verified. Sensitive actions must retain HARRY's explicit permission/approval boundaries and audit trail. Keep the source repository unchanged as a backup until HARRY's migration is validated.
