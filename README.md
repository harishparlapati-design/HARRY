# HARRY — Personal AI Assistant Knowledge & Engineering Hub

Private source-of-truth repository for the HARRY assistant vision, approved personal context, project specifications, engineering standards, and safe self-improvement workflow.

## What this repository is
This repository is the curated knowledge and governance layer for HARRY. It is designed to be ingested by HARRY as an administrator-approved skill library. It is not a claim that every referenced application has already been merged, deployed, or migrated.

## Start here
1. [Core vision](docs/CORE_VISION.md)
2. [Conversation behaviour](docs/CONVERSATION_BEHAVIOUR.md)
3. [Security and autonomy policy](security/SECURITY_AND_AUTONOMY.md)
4. [Project index](projects/PROJECT_INDEX.md)
5. [Repository integration plan](engineering/REPOSITORY_INTEGRATION.md)
6. [Skill approval workflow](skills/SKILL_IMPORT_AND_APPROVAL.md)

## Run the HARRY core (text foundation)
The `harry_core/` package is the first runnable, tested part of HARRY. It uses only the Python standard library.

- Show configuration and tools: `python -m harry_core --check`
- One message: `python -m harry_core --once "Hello"`
- Text chat: `python -m harry_core`
- Tests: `python -m unittest discover -s tests -p "test_*.py"`

Environment variables: `HARRY_DATA_DIR`, `HARRY_OLLAMA_HOST`, `HARRY_OLLAMA_MODEL`.
Chat needs a local Ollama server. Without it, HARRY says it cannot answer instead of faking a reply.

## Structure
- `admin/`: approved user profile and preferences. Treat as private personal data.
- `docs/`: product vision, behaviour, memory and language requirements.
- `security/`: authentication, authorization, privacy and self-modification boundaries.
- `projects/`: requirements and status notes for each known project.
- `skills/`: importable skill specifications and approval process.
- `engineering/`: repository inventory, testing, release and operations guidance.
- `integrations/`: authorized social platform integration requirements.

## Important truthfulness rule
Project descriptions in this repository are specifications/context, not proof of implementation. Verify each source repository, current branch, CI, deployment and runtime before reporting status. Never claim a feature is complete without evidence.

## Privacy
This repository is private because it contains personal profile context and local machine paths. Do not copy this content to a public repository, public website, model-training corpus, or external service without explicit approval. Keep secrets, tokens, passwords, OAuth credentials, private keys, voice samples and biometric data out of Git entirely.

## Current migration boundary
The known source repositories are catalogued in `projects/PROJECT_INDEX.md`. This knowledge hub does not silently overwrite or merge those repositories. Code migration requires inspection, a scoped branch, tests, and a reviewable change set.
