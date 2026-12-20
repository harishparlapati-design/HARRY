# HARRY architecture and delivery blueprint

## Core services
- Client applications: responsive web/mobile UI, chat, voice controls, approvals and task status.
- Conversation orchestrator: intent parsing, context resolution, planning, tool routing and response composition.
- Context service: project records, approved preferences, summaries, retention and correction controls.
- Knowledge service: read-only ingestion, provenance, untrusted-content scanning and skill proposals.
- Tool gateway: typed contracts, server-side authorization, quotas, timeouts, idempotency and audit events.
- Provider adapter: local/hosted model selection; credentials remain server-side.
- Voice pipeline: speech recognition, language detection, turn-taking, TTS, chunking, retry and resume.
- Engineering worker: isolated workspaces, branches, CI, preview builds and rollback metadata.
- Admin service: RBAC, MFA/step-up, session revocation, approvals and audit.

## Request lifecycle
Authenticate → resolve intent → retrieve only relevant approved context → plan and risk-classify → authorize tools → execute permitted actions → verify outputs → update project state → report evidence and remaining work.

## Engineering gates
Every change should have a scoped issue/plan, isolated branch, regression tests, security tests where relevant, CI evidence, review summary and rollback path. Failed checks block release. Production deploys and protected security/data actions require explicit administrator approval.

## Truthful status reporting
Report repository commits, test results, workflow status and live deployment separately. A successful GitHub commit does not prove that an application runs; a successful Pages deployment does not mean the assistant backend is hosted.