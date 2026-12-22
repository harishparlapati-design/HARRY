# Implementation status and verification ledger

This file distinguishes imported source code from features that have been verified on a running HARRY installation.

| Area | Current status | Evidence / next gate |
|---|---|---|
| HARRY knowledge, security and project context | Preserved from the original HARRY main branch | Existing HARRY files remain in the target tree |
| Runnable assistant baseline | Merged into HARRY `main` by PR #4 from AI-ASSITANYT `dev` commit `b10775195a5d20c236d96ba81ee47228f805deda` | GitHub Actions passed on Python 3.10/3.11 (Windows + Ubuntu) and Windows packaging; local PC startup remains |
| Application files | 115 text/source files imported and merged, including `main.py`, `harry_core/`, `tools/`, `tests/`, requirements, docs and Windows packaging sources | Compare migration branch and run full test matrix |
| Local Windows startup | Launcher and run guide now included | Must be run on the owner's PC; no local runtime is available to this GitHub integration |
| Text chat and dashboard | Implemented in imported source | Verify diagnostics, Ollama fallback and browser dashboard locally |
| Task planning, tools and memory | Implemented in imported source with tests | Run CI and local smoke tests; verify each real desktop capability |
| Voice and speaker verification | Source modules imported; personal audio/profile/model files intentionally excluded | Install optional packages and local models; test microphone/speakers on Windows |
| Self-development and autonomous coding | Source modules and approval tests imported | CI plus review of approval, isolation, protected paths and rollback behavior |
| Learning Hub/social connectors | Not included from unmerged AI-ASSITANYT PR #10 | Separate migration and provider OAuth/security validation |
| Secure tunnel runner | Not included from unmerged AI-ASSITANYT PR #11 | Separate Windows + Cloudflare Access validation |
| Attachment analysis | Not included from unmerged AI-ASSITANYT PR #12 | Separate migration and file-boundary tests |
| Freebuff MCP | Not included from unmerged AI-ASSITANYT PR #13 | Separate local Windows/Freebuff test |
| ChatGPT-Freebuff bridge | Architecture PR #14 is documentation-only and not included as a live integration | Requires separate implementation and end-to-end validation |
| Tenant isolation | Not included from unmerged AI-ASSITANYT PR #15 | Separate migration and multi-account tests |
| Repository visibility | GitHub currently reports HARRY as public | Owner should change visibility before storing private personal data |

## Migration exclusions

Do not import virtual environments, caches, compiled files, runtime databases, local configuration, credentials, voice recordings, speaker profiles, local speech-model directories or generated build outputs. Keep these local and ignored by Git.

## Verification rule

A source file, pull request, successful commit, or passing isolated test is not proof that the complete assistant works on the target Windows PC. Mark a capability complete only after the relevant CI checks and local runtime acceptance tests pass.
