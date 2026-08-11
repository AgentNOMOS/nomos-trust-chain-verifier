# verifier/

- `nomos_repro_verify.py` — the published stateless 21-check verifier,
  **byte-identical** to https://agentnomos.com/proof/full-chain/nomos_repro_verify.py
  (sha256 0fd0b168fa943ea1b65b74a37909c8b6e9342721373dcb328b522579f34424de).
  Not modified here, ever; upstream publishes, this repo mirrors.
- `verify_bundle.py` — thin fail-closed wrapper: refuses unparseable input,
  non-object JSON, and unsupported top-level `schema` versions
  (`UNSUPPORTED_SCHEMA`, exit 1), then delegates to the core verifier
  unchanged. Exists because the published v1 core does not gate the top-level
  schema field itself (proposed upstream as v1.1 — see CHANGELOG).

Both are offline-first: pass `--allow/--deny/--jwks` and no network is
touched. Neither can call the paid route, touch a wallet, or sign anything —
there is no code path for any of that.
