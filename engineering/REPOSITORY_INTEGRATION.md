# Repository integration plan

This hub is the source of project context and governance, not a reason to flatten every application into one repository.

## Known repositories to inspect
- AI-ASSITANYT — HARRY assistant codebase; inspect PRs, branches, CI, secrets and public history before migration.
- harry-stateconnect and jntua-student-hub — student hub candidates; determine canonical code and data ownership.
- portfolio — mechanical design portfolio candidate.
- SOIDWORKS — CAD learning/model repository.
- register — inspect purpose before assigning it to a project.

## Migration workflow
1. Read each repository's default branch, tree, open PRs, CI, license and recent commits.
2. Search current and historical content for secrets, personal data, voice/biometric files, generated environments and private records.
3. Record source commit SHA and project ownership.
4. Choose integration method: keep independent repository, link as submodule, publish package, or migrate selected source with attribution.
5. Work on a feature branch; do not overwrite default branches or rewrite history without explicit approval.
6. Run the project test suite and security checks; open a reviewable PR.
7. Verify deployment separately and record exact URL and workflow run.

## Public/private boundary
Personal profile data, local paths, private conversations, student records, voice samples, credentials and admin-only skill data remain private. Public portfolio/site content must be separately reviewed and intentionally published.