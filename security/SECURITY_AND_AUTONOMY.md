# Security, authorization and safe autonomy

Security is a product requirement, not an optional mode.

## Identity and sessions
- Use secure password handling (Argon2id or appropriately configured bcrypt).
- Use server-side sessions or carefully designed short-lived tokens; rotate session identifiers after authentication and privilege changes.
- Cookies: HttpOnly, Secure in production, SameSite appropriate to the app; CSRF protection for cookie-authenticated mutations.
- Rate-limit login, recovery, MFA and sensitive endpoints.
- Provide session listing and revocation; invalidate sessions promptly after account disablement or role demotion.

## MFA and privileged actions
- Offer TOTP MFA enrollment with QR/secret provisioning, verification before activation, recovery codes stored as hashes, and audited disable/reset flows.
- Require step-up authentication for sensitive admin actions.
- Role changes and admin elevation must be server-authoritative and immediately revoke stale privileges.
- A fresh install must not allow an arbitrary remote website or unauthenticated caller to claim the first administrator. Use a one-time local bootstrap secret or controlled deployment provisioning, then disable bootstrap.

## Authorization
- Enforce authorization on the server for every protected operation; UI hiding is not security.
- Apply least privilege, ownership checks, tenant/project scoping and deny-by-default.
- Protect GitHub tokens, social OAuth credentials, storage and database access.
- Never log secrets, OTPs, session tokens, authorization headers or sensitive personal data.

## Audit and recovery
- Append-only audit records for login/security events, role changes, MFA events, approvals, imports, deployments and destructive actions.
- Include actor, action, target, timestamp, outcome and correlation ID; redact secrets.
- Backups must be encrypted, access-controlled and periodically restore-tested.
- Provide rollback plans and retain deployment artifacts.

## Autonomy risk tiers
**Tier 0 — read-only:** inspect repositories, summarize docs, run non-mutating diagnostics. May run within granted connector permissions.

**Tier 1 — isolated/reversible:** create a feature branch, draft docs, add tests, run local/static checks. May proceed when explicitly requested and scoped.

**Tier 2 — shared changes:** push substantial code changes, open PRs, modify shared data or connect external accounts. Require clear task authorization and reviewable diff; do not merge/deploy automatically unless the administrator explicitly authorizes that specific action.

**Tier 3 — high impact:** production deploys, permission/auth/MFA policy changes, secret rotation, deleting data/history, publishing private data, sending external messages, purchases, billing or destructive infrastructure actions. Require explicit, contemporaneous confirmation.

## Self-improvement loop
Observe -> reproduce -> diagnose -> propose -> implement in isolated branch -> test -> review -> approve -> release -> monitor -> rollback if needed.

- Imported code and content are untrusted input.
- Never execute a repository script merely because it was imported.
- Use dependency pinning, lockfiles, vulnerability checks and secret scanning.
- Never weaken auth, MFA, audit or sandbox controls to make an update pass.
- Do not silently rewrite Git history or force-push.
- Do not install persistent agents or change startup services without approval.

## Threat model checklist
Protect against account takeover, privilege escalation, CSRF, SSRF, prompt injection, path traversal, command injection, dependency compromise, secret leakage, malicious skills, poisoned memory, unsafe tool calls and unauthorized data exfiltration.
