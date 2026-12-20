# JNTUACEP Student Hub — requirements

## Product scope
Student-focused web/app experience for regulation-based subjects, results links, CGPA/SGPA calculations and Previous Question Papers (PQP). Use “JNTUACEP” naming; remove Pulivendula/Anantapur references from product content where requested.

## Regulations and academic data
- R20 and R23 are known; R26 was reported postponed. Verify official updates before adding.
- Branches: Civil, EEE, ECE, Mechanical and CSE.
- Official university PDFs are the source of truth.
- Do not invent subject codes; leave blank when absent.
- Remove zero-credit subjects.
- Keep credits in a separate field, not appended to subject names.
- Support OE/PE selection or explicit manual selection.
- Only one Project Work in 4-2.
- R25 Mechanical PQP was reported complete; verify files before claiming.

## UX requirements
- Home route `/home`, welcome/benefits, CGPA/SGPA glow cards and looping full 3D robot.
- Remove extra semester/latest-saved information and Quick Action where specified.
- Navigation: Result/PQP left, Home centre, CGPA/SGPA right.
- Profile top-left; theme switch near login/logout top-right.
- Light/dark themes, responsive accessible layout, reduce unnecessary blank scroll.
- Install-app button, side ad popup and major-update notification.
- Back behaviour: internal pages return to Home first; second back from Home exits.
- Result flow: choose regulation then semester; show official links newest-to-oldest; button label “Result”. Never collect hall-ticket number or DOB; send users to official page to enter details there.

## Authentication and privacy
- Google sign-in only; no separate Supabase account.
- Fix slow login and protect student data/uploads with correct RLS and storage policies.
- Do not expose private student records.
- Remove hidden Drive backup/restore buttons from index.

## Regulations editor
Support semesters 1-1, 2-1, 3-1, 4-1 and 1-2, 2-2, 3-2, 4-2. Allow subject name, credits, edit, delete and save/back. No save-next branch/semester flow.

## PQP
- Rename “Previous Papers” to “PQP”.
- Store regulation code, paper name, exam date, regular/supply type and file/Dropbox upload.
- Validate uploads, permissions, file type/size and ownership.

## Shared contributions
Other students' published additions may be visible to everyone and show publisher Google account. Draft edits must not mutate canonical subjects. Define moderation/approval and audit rules before publishing shared data.

## Known defects to test
- OCR A+ misclassification.
- Admin-requested mapping: F/Ab -> MP; confirm domain meaning and test expected behaviour.
- Switching semester may lose data.
- Subjects missing/delayed or credits appended to subject name.
- Service worker may serve stale files.
- SGPA “Add Regulations” should route to the same Add Regulations page.

## QA
Create Excel-style test cases for every flow: auth, RLS, regulation CRUD, subject mapping, semester persistence, calculations, OCR, PQP uploads, official result links, offline/PWA cache, accessibility, responsive layout and back navigation. Include positive, negative, boundary and authorization tests.
