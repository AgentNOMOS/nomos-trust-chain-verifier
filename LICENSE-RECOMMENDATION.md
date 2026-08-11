# License recommendation (no licensing is changed by this candidate)

Recommendation for the operator, to be decided before the repository is pushed:

- **Verifier code + test harness (`verifier/`, `tests/`, `test-vectors/generate_tampered.py`): Apache-2.0.**
  Rationale: permissive enough that any third party (including commercial
  verification services) can embed the verifier without friction; the explicit
  patent grant matters for anything signature-adjacent; attribution survives.
- **Documentation and reference vectors (`docs/`, `examples/`, positive vectors): CC-BY-4.0.**
  Rationale: the vectors' value is faithful redistribution with attribution;
  CC-BY keeps quoting and republishing (e.g. in an independent verification
  report) unambiguous.

Notes:
- This file deliberately ships **instead of** a `LICENSE` file: the candidate
  must not create licensing facts. The operator adds the actual `LICENSE`
  (and per-directory notices if dual-licensing) at publish time.
- The published verifier on agentnomos.com currently carries no explicit
  license header; publishing this repo under Apache-2.0 requires the operator
  (as author) to confirm that grant — a one-line decision, flagged in the
  release-candidate approval matrix.
- Existing repositories (e.g. nomos-governed-x402-hedera) keep their current
  licensing untouched.
