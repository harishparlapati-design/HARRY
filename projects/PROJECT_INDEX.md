# Project index and source-of-truth map

This index consolidates project context shared by the administrator. Repository contents and live deployment state must be inspected before implementation claims.

| Project | Known source / candidate | Purpose | Current evidence status |
|---|---|---|---|
| HARRY AI | `harishparlapati-design/AI-ASSITANYT` | Personal AI assistant | Existing repo; inspect branches, PRs, secrets and CI before migration |
| JNTUACEP Student Hub | `harishparlapati-design/harry-stateconnect` (private), `harishparlapati-design/jntua-student-hub` (public) | Student results, CGPA/SGPA, PQP and regulations | Relationship/canonical source must be verified |
| Mechanical portfolio | `harishparlapati-design/portfolio` candidate | Mechanical design career portfolio | Verify repository and local source |
| SolidWorks work | `harishparlapati-design/SOIDWORKS` | CAD models / learning work | Inspect file types and licensing |
| CADAM prompt-to-CAD | Local path previously reported; repo mapping unknown | Prompt-driven CAD generation | Inspect before deciding source repository |
| WireLab | Repository mapping unknown | Educational household wiring simulator | Specification only until repo located |
| Telugu/English TTS | Candidate `rohithkodali/btp-tts` (ownership/licence verify) | Multilingual text-to-speech | Verify repo access, license and current code |
| Register / other | `harishparlapati-design/register` | Purpose needs inspection | Unknown |

## Repository inventory rules
For every source repository record:
- full name, visibility, default branch and permissions;
- latest commit SHA/date and open PRs/issues;
- project purpose and actual stack;
- build/test/lint commands;
- CI status and deployment target;
- secrets/configuration required (names only, never values);
- known risks, unresolved defects and migration status.

## Known safety concern
A prior inspection of the public `AI-ASSITANYT` repository reported personal voice profile/sample files and a committed virtual environment in public history. Re-check current state. Removing a file in a later commit does not erase historical blobs. Do not merge or republish affected content; history rewrite requires explicit approval and coordination.

## Migration policy
HARRY is the central knowledge/governance hub, not a blind code dump. Keep independent applications in their own repositories unless a deliberate monorepo migration is approved. Link source repositories and preserve attribution/licences. Never copy secrets, personal voice samples, private student records or generated runtime data.
