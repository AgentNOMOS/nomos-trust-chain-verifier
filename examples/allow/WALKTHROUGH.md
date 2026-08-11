# ALLOW walkthrough — one real $0.001 purchase, field by field

The vector: `test-vectors/positive/allow-reference.json`
(schema `nomos.reproducibility.allow_reference.v1`, revision r1.1, generated
2026-08-11 from evidence sealed on 2026-08-10). Digests below are abbreviated;
the vector carries them in full.

## 1. `request` — what was asked, publicly committed

- `public_capability`: `nomos_full_chain_verification`, `POST
  https://tooloracle.io/v2/nomos_full_chain_verification`, price $0.001 USDC
  (atomic `1000`, protocol x402).
- `intent_document`: the represented intent. Its 13 core fields (schema,
  intent_id `int1_9491e3df…`, consumer, subject, **requested_capability
  `RWA_REGISTRY_STATS_READ`**, requested_action, route
  `/v1/rwa/registry/stats`, method, purpose, constraints, created_at,
  expires_at, nonce) canonicalize to `intent_digest = action_digest =
  sha256:8b49d61c…` — **check 1** recomputes this.
- The `purpose` string contains the x402 idempotency key and the payer
  address, so the payment identity is *inside* the digest (**check 12**).

## 2. `payment` — the money leg

- `eip155:8453` (Base Mainnet), USDC, `amount_atomic 1000` = $0.001.
- `payer`: `0x02a1d1dd…1d0a21`, `payer_class: KNOWN_CANARY` — the operator's
  own self-test wallet, published as such (this vector demonstrates machinery,
  not adoption).
- `settlement_tx`: `0xcf496bca…b85afb` — inspect on any public Base explorer
  (**check 13**).

## 3. `policy`, `security_evidence`, `authorization` — the decision leg

- Policy `2026-08-10.r2.oraclenet-secfresh` with digest commitments
  (**check 6** proves the signed receipt carries exactly these).
- `security_evidence.evidence_digest sha256:f2ebfb09…`: the security-evidence
  snapshot current at decision time; freshness is enforced fail-closed at
  admission. The evidence document itself is not public — its digest is the
  public commitment, cryptographically bound in the receipt (**check 7**).
- `authorization`: `admission_evaluation` → `ALLOW_READ_ONLY`, decision
  `adm1_8a489aa2…` with `decision_digest sha256:4c48f6f3…` (**check 10**).

## 4. `match` — intent ↔ offer

`mat1_1103492f…` binds intent `int1_9491e3df…` to offer `ofr1_2fed3908…`,
`task_fit: TASK_FIT_CONFIRMED`, and `match_digest sha256:94281d68…`
recomputes from exactly these fields (**check 11**).

## 5. `execution` — what actually ran

`exe1_90391442…`, backend contacted once, HTTP 200, 2,753 response bytes,
`response_sha256 30b38d6d…`. The underlying action is one governed, read-only
registry-statistics read — deliberately harmless.

## 6. `receipt` — the load-bearing artifact

The receipt core (21 fields) is signed with Ed25519, kid
`exr1_40c4bc9a9f61988b` (in the public JWKS — **check 3**), signing domain
`nomos.execution.receipt.v1` (**check 4** verifies the signature). Under that
one signature it binds: the intent digest (**check 5**), policy
version+digest (**6**), evidence digest (**7**), execution id + state
`EXECUTION_COMPLETED` (**8**), backend response hash (**9**), decision
id+digest (**10**), and the full intent↔offer match block. `receipt_digest`
itself recomputes from the canonical core (**check 2** — note the
number-lexeme rule in `docs/verification.md`).

## 7. `outcome` and `governance` — the tail

Outcome row `obs1_fffa360e…` (status OBSERVED) and governance shadow
`shd1_6a6dad09…` (S10 observes asynchronously and never influences the live
decision). Both are `EVIDENCE_INSPECTABLE_ONLY`: referenced and
consistency-checked (**check 14**), operator-attested, honestly not
independently re-derivable.

## 8. `replay` and `execution_trace`

r1.1 additions: the exact verifier replay command and a 10-event sealed
timeline (payment_verified → intent_bound → offer_bound →
security_evidence_verified → admission_allowed → execution_completed →
receipt_signed → settlement_confirmed → outcome_recorded → shadow_observed).

**What this adds up to:** the settlement proves money moved; checks 1–14 prove
that this specific money is bound to this specific represented intent,
decided under a committed policy with committed security evidence, executed
once with a committed result, and signed — with any single-field tampering
breaking a check (see `tests/`).
