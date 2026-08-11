# Verification internals — the 21 checks

`verifier/nomos_repro_verify.py` is a byte-identical copy of the published
verifier (`https://agentnomos.com/proof/full-chain/nomos_repro_verify.py`).
Stdlib-only; `cryptography` optional for the single Ed25519 check (without it:
NOT_RUN, exit 2). Exit codes: 0 all pass · 1 any FAIL · 2 pass with NOT_RUN.

## Canonical JSON (every digest uses this)

`sha256` over the UTF-8 bytes of the object serialized with **sorted keys**,
separators `(",", ":")` (no spaces), non-ASCII unescaped — i.e. Python's
`json.dumps(obj, sort_keys=True, separators=(",",":"), ensure_ascii=False)`.

**Number-lexeme preservation:** when re-serializing a document you parsed, a
naive parser will corrupt digests by rewriting number lexemes (`5.0` → `5`).
The verifier parses with `parse_float`/`parse_int` hooks that keep every number
as its verbatim source lexeme (`_Lex`), so canonicalization is byte-faithful.
If you write your own verifier, you must do the same or operate on raw bytes.

## Verifiability classes

- `CRYPTO` — signature/public-chain evidence (public JWKS, Base explorer).
- `RECOMP` — deterministic recomputation from the published documents alone.
- `INSPECT` — operator-attested store evidence: consistency-checked only,
  **not** independently provable. Never quote an INSPECT PASS as independent
  proof.

## ALLOW checks (14)

| # | Check | Class | What it proves |
|---|---|---|---|
| 1 | `allow.intent_digest_recomputes` | RECOMP | sha256 over the canonical intent core (13 fields: schema, intent_id, consumer_id, subject_id, requested_capability, requested_action, route, method, purpose, constraints, created_at, expires_at, nonce) equals `intent_digest` equals the bundle's `action_digest` |
| 2 | `allow.receipt_digest_recomputes` | RECOMP | sha256 over the canonical receipt core (lexeme-preserved) equals both published `receipt_digest` fields |
| 3 | `allow.kid_in_public_jwks` | CRYPTO | the receipt's signing kid exists in the public JWKS as OKP/Ed25519 |
| 4 | `allow.ed25519_signature_valid` | CRYPTO | Ed25519 over `"nomos.execution.receipt.v1" ‖ 0x00 ‖ canonical(receipt core)` verifies with that key |
| 5–10 | `allow.receipt_binds_{action_digest, policy, security_evidence, execution, response_hash, decision}` | RECOMP | the signed receipt core carries exactly the bundle's action digest, policy version+digest, evidence digest, execution id (+`EXECUTION_COMPLETED`), backend response sha256, and decision id+digest |
| 11 | `allow.match_digest_recomputes` | RECOMP | the intent↔offer match digest recomputes from the published match fields (`TASK_FIT_CONFIRMED`, empty reason codes, matched_at) |
| 12 | `allow.payment_bound_in_action` | RECOMP | the x402 idempotency key and payer address appear inside the digested intent `purpose` — payment cannot be re-attached to a different action |
| 13 | `allow.settlement_tx_present` | CRYPTO | a well-formed Base transaction hash is published; inspect it on any public `eip155:8453` explorer |
| 14 | `allow.outcome_and_shadow_referenced` | INSPECT | outcome and governance-shadow rows are referenced (consistency only) |

## DENY checks (7)

| # | Check | Class | What it proves |
|---|---|---|---|
| 15 | `deny.intent_digest_recomputes` | RECOMP | the refused intent's digest recomputes identically to the ALLOW rule |
| 16 | `deny.rule_recomputes` | RECOMP | the published mismatch rule recomputes: requested capability ≠ the route capability that the **signed ALLOW receipt** binds, same route |
| 17 | `deny.refused_before_execution` | RECOMP | decision REFUSED at the intent layer, HTTP 403 |
| 18 | `deny.no_settlement_claimed` | RECOMP | `payment.involved=false` and no `settlement_tx` string anywhere in the document |
| 19 | `deny.counters_zero_delta` | INSPECT | all pipeline counters delta 0; only the append-only refusal store +1 (operator-attested) |
| 20 | `deny.non_execution_flags` | RECOMP | no execution/settlement/receipt/outcome/admission artifacts created |
| 21 | `deny.same_policy_as_allow` | RECOMP | the DENY was decided under the same policy version and capability-map digest as the ALLOW |

## Honest boundary

The verifier does **not** re-evaluate the internal NOMOS policy (not public),
does not wall-clock-check the historical fixture's `expires_at`, and — in its
published v1 — does not gate the top-level bundle `schema` field (the
fail-closed gate lives in `verify_bundle.py` and is proposed upstream). A full
list of what a PASS does and does not mean:
[`claim-boundary.md`](claim-boundary.md) and
[`threat-model.md`](threat-model.md).
