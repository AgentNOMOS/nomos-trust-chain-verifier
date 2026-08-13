# verifier/

- `nomos_repro_verify.py` — the published stateless 21-check verifier,
  **byte-identical** to https://agentnomos.com/proof/full-chain/nomos_repro_verify.py
  (sha256 f6c5fd0be8d9d352d712aaf3fdf56748c06c2046fcf097655d39741ad35f00fb).
  Not modified here, ever; upstream publishes, this repo mirrors.
- `verify_bundle.py` — thin fail-closed wrapper: refuses unparseable input,
  non-object JSON, and unsupported top-level `schema` versions
  (`UNSUPPORTED_SCHEMA`, exit 1), then delegates to the core verifier
  unchanged. Exists because the published v1 core does not gate the top-level
  schema field itself (proposed upstream as v1.1 — see CHANGELOG).

Both are offline-first: pass `--allow/--deny/--jwks` and no network is
touched. Neither can call the paid route, touch a wallet, or sign anything —
there is no code path for any of that.
