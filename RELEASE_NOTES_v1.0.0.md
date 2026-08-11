# nomos-trust-chain-verifier v1.0.0 — proposed release notes (DRAFT, not tagged)

First public release. What you can do with it, in one minute, offline:

    python3 tests/run_vectors.py

That re-verifies a real $0.001 production transaction on Base Mainnet — from
represented intent through authorization and execution to an Ed25519-signed
receipt and outcome — and proves the verifier fail-closes on four classes of
tampering (signature, intent, capability, schema version). No wallet, no
account, no network access needed.

Contents
- Stateless 21-check verifier (byte-identical copy of the published artifact)
- Fail-closed wrapper adding an unsupported-schema gate
- Production ALLOW and DENY reference bundles + public JWKS (sealed copies)
- 4 deterministic tampered vectors + digest ledger + offline harness (12 expectations, all green)
- Docs: architecture (eleven-stage S0–S10), claim boundary, threat model,
  protocol mapping (A2A/x402/MCP/AP2/XRPL/ERC-8004), live capability, verification internals

Honesty corner (read before quoting)
- The reference ALLOW is our own authorized canary purchase, labeled as such.
- No independent external verification has been published yet — this release
  exists to invite one. Template included; we will link PASS or FAIL results.
- Claim ceiling: execution-bound proof. NOMOS proves continuity from the
  represented intent onward; it does not prove that the represented intent was
  the correct interpretation of the human's underlying meaning.
