# Contributing

The most valuable contribution is an **independent verification report** —
run the vectors (and optionally the live route), then file your result with
the template in `templates/independent-verification-report.md`, pass or fail.

Also welcome:
- Verifier ports (other languages) that reproduce the 21 checks bit-exactly —
  the canonical-JSON and number-lexeme rules in `docs/verification.md` are the
  hard part; add your port under `ports/<lang>/` with its own tests.
- New tamper vectors: add a case to `test-vectors/generate_tampered.py` (must
  change exactly the bytes it claims to change, deterministic) and an
  expectation to `tests/run_vectors.py`.
- Documentation fixes, especially anywhere our wording exceeds
  `docs/claim-boundary.md` — that is a bug.

Ground rules:
- `verifier/nomos_repro_verify.py` mirrors the published artifact byte-for-byte;
  changes there must land on the published side first (maintainers handle that).
  PRs touch the wrapper/harness instead.
- `test-vectors/positive/*` are sealed copies of published evidence — never
  edited, only replaced wholesale when upstream publishes a new revision.
- No PR may add a secret, a private key, wallet code, or a call to the paid
  route in CI.
- Tests must pass offline: `python3 tests/run_vectors.py` → exit 0.
