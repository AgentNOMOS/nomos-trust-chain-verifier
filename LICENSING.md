# Licensing

This repository is dual-licensed. Every file in the repository is assigned to
exactly one of the categories below. This file is binding; it replaces the
earlier `LICENSE-RECOMMENDATION.md`, which was a non-binding recommendation.

## Apache-2.0 scope (software and configuration)

The following current software/configuration files are licensed under the
Apache License, Version 2.0:

- `verifier/nomos_repro_verify.py`
- `verifier/verify_bundle.py`
- `tests/run_vectors.py`
- `test-vectors/generate_tampered.py`
- `.github/ISSUE_TEMPLATE/config.yml`

The full terms are in [`LICENSE`](LICENSE).

## CC-BY-4.0 scope (documentation and reference materials)

The following current documentation and reference materials are licensed under
the Creative Commons Attribution 4.0 International license (CC-BY-4.0):

- every Markdown file (`*.md`) anywhere in the repository, including:
  - the root documentation files (`README.md`, `CONTRIBUTING.md`,
    `CHANGELOG.md`, `SECURITY.md`, `DISCUSSIONS_CATEGORIES.md`,
    `RELEASE_NOTES_v1.0.0.md`, `REPO_TOPICS.md`);
  - `.github/ISSUE_TEMPLATE/*.md`;
  - `docs/**`;
  - `examples/**`;
  - `templates/**`;
  - `tests/README.md`;
  - `verifier/README.md`;
  - `test-vectors/DIGESTS.md`;
  - `test-vectors/NOTE.md`;
  - `LICENSING.md` (this file);
- every JSON reference or derived test vector under:
  - `test-vectors/positive/*.json`;
  - `test-vectors/tampered/*.json`.

The full terms are in [`LICENSE-CC-BY-4.0`](LICENSE-CC-BY-4.0).

### Attribution

When redistributing or adapting CC-BY-4.0 material from this repository, use
the following attribution:

“AgentNOMOS by FeedOracle Technologies, NOMOS Trust Chain Verifier
documentation and reference vectors,
https://github.com/AgentNOMOS/nomos-trust-chain-verifier”

Adaptations must identify that changes were made and must retain a link to the
CC-BY-4.0 license (https://creativecommons.org/licenses/by/4.0/).

## Legal-text and trademark boundary

- `LICENSE` and `LICENSE-CC-BY-4.0` are canonical license texts and are
  governed by their own terms.
- These licenses do not grant rights to the AgentNOMOS, NOMOS or FeedOracle
  names, marks or logos beyond attribution and ordinary nominative reference.
- Third-party material, if ever added to this repository, remains governed by
  its own identified terms.
- No warranty or certification is created by licensing this repository.
- Licensing the test vectors does not change their evidentiary limitations or
  the `EXECUTION_BOUND_PROOF` claim ceiling documented in
  `docs/claim-boundary.md`.
