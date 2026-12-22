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

## Running HARRY locally

### Current status
The current `HARRY` repository is a knowledge, specification, and engineering-governance repository. Its current `main` branch README and repository contents do not establish a runnable assistant entry point. The assistant implementation is still in the separate `AI-ASSITANYT` source repository and has not yet been migrated and validated here.

**Therefore, HARRY cannot yet be launched as a complete local assistant from this repository alone.** Do not assume commands such as `python main.py` or `python harry.py` work from this repository until the application code and its supported entry point have been integrated and tested.

### Get the HARRY repository
On Windows, install Git and Python only when the eventual application requirements specify a supported Python version. Then clone the main repository:

```powershell
git clone https://github.com/harishparlapati-design/HARRY.git
cd HARRY
```

This creates a local working copy in the current folder. It does not launch the assistant.

### Update an existing local copy
From inside the cloned HARRY folder:

```powershell
git pull origin main
```

### Launching the assistant
A verified launch command, dependency installation steps, environment-variable list, and local URL (if a web UI is provided) will be documented here after the assistant implementation from `AI-ASSITANYT` is migrated into this repository, its configuration is made safe, and the Windows startup path is tested end to end.

For desktop automation (including controlling applications installed on the Windows PC), HARRY will need a local runtime/agent on that PC. A GitHub repository or cloud-only session cannot directly operate local desktop applications by itself.

### Migration rule
`HARRY` is the permanent main repository and source of truth. Bring required assistant features from `AI-ASSITANYT` into HARRY without overwriting existing HARRY work. Exclude virtual environments, secrets, credentials, runtime databases, personal voice recordings, biometric profiles, caches, and generated build artifacts. Keep the source repository unchanged as a backup until the migration and tests are complete.
