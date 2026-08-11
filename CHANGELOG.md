# Changelog

## [Unreleased]
- Established repository licensing: Apache-2.0 for software/configuration and
  CC-BY-4.0 for documentation/reference materials; the exact file-level scope
  is defined in `LICENSING.md`.
- Proposed upstream (v1.1 of the published verifier): move the fail-closed
  top-level `schema` gate from `verifier/verify_bundle.py` into the core
  verifier itself, so a bare core run also refuses unknown bundle versions.

## [1.0.0] — proposed (not yet tagged)
- Initial public release: published verifier (verbatim), fail-closed wrapper,
  positive vectors (production ALLOW + production DENY + public JWKS),
  4 deterministic tampered vectors with digest ledger, offline test harness
  (12 expectations), field-by-field walkthroughs, docs (architecture,
  claim boundary, threat model, protocol mapping, live capability,
  verification internals), independent-verification report template.
