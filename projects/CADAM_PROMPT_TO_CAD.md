# CADAM — prompt-to-CAD

## Goal
A local-first prompt-to-CAD application that converts natural-language design intent into editable CAD geometry and exports usable engineering files. It must be more than a thin plugin wrapper.

## Starting reference
A TVS Raider 125 cc model was named as the initial target, with a PDF reference. Confirm exact reference document, dimensions, scope and IP rights before modelling or publishing.

## Previously reported workspace
`C:\Hareesh\CADAM-master\CADAM` — verify existence before use.

## Engineering requirements
- Separate prompt interpretation, parameter/schema validation, geometry generation, CAD-kernel adapter, preview and export.
- Use explicit units, coordinate systems, tolerances and parameter constraints.
- Validate watertightness/manifold geometry where applicable.
- Preserve editable feature history when supported.
- Provide deterministic generation from a versioned prompt/spec.
- Show assumptions and dimensions; do not fabricate exact manufacturer dimensions.
- Add geometry validity tests and regression fixtures.

## Environment blockers previously reported
Docker daemon unavailable at one point; later Docker was reported installed. Verify live state. Google OAuth credentials were missing in an earlier setup; configure through secret manager/environment, never commit credentials.

## Safety and licensing
Generated geometry is not automatically certified for manufacture or road use. Respect CAD kernel, dataset and reference-model licences. Avoid claiming OEM accuracy without validated dimensions.
