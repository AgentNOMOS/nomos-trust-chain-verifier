# DENY walkthrough — a real production refusal, field by field

The vector: `test-vectors/positive/deny-reference.json`
(schema `nomos.reproducibility.deny_reference.v1`). This is not a lab mock —
it is a one-time production refusal from 2026-08-11T07:00:08Z, published
because **a refusal that produces no evidence cannot be audited**.

## 1. `request` — what was refused

An intent (`int1_5857aaae…`) requesting capability
**`RWA_REGISTRY_EXPORT_READ`** on route `/v1/rwa/registry/stats` (GET). Its
digest recomputes exactly like the ALLOW's (**check 15**) — refused intents
are digested with the same seriousness as approved ones.

## 2. `policy_evaluation` — why, deterministically

The published task-fit rule: *the intent's requested_capability must equal
the route's declared capability.* The route's capability is not taken on
faith — it is read from the **signed ALLOW receipt**, which binds
`capability_id: RWA_REGISTRY_STATS_READ` for the same route under Ed25519.
`EXPORT_READ ≠ STATS_READ` → decision `REFUSED`, `task_fit:
TASK_FIT_MISMATCH`, reason `REQUESTED_CAPABILITY_NOT_ROUTE_CAPABILITY`,
HTTP **403** at the `nomos-intent` layer — i.e. **before** any execution
(**checks 16, 17**). The rule recomputes from public data; you do not need
the internal policy to re-derive this particular decision.

## 3. `payment` — nothing to see, provably

`involved: false`, and **check 18** scans the entire document: the string
`settlement_tx` does not occur. A refusal must not smuggle in a settlement
claim.

## 4. `non_execution` — the zero-delta core

All five artifact flags false (no execution, no settlement, no receipt, no
outcome, no admission decision — **check 20**), and ten pipeline counters
(execution, execution_receipt, decision, decision_non_allow, observation,
shadow_evaluation, intent_accepted, intent_offer_match, intent_refusal,
x402_settlement_confirmed) all show **delta 0 except `intent_refusal: +1`**
(**check 19**). The refusal store is append-only (UPDATE/DELETE refused by
triggers); the row is `seq 390`, request `rq-694cc5bb0cc4fe2c`, recorded
2026-08-11T07:00:08Z.

Honesty label: counters are `EVIDENCE_INSPECTABLE_ONLY` — operator-attested
store evidence, consistency-checked by the verifier, not independently
re-derivable from outside. Stated, not hidden.

## 5. `policy` — same law for yes and no

**Check 21** proves the DENY was evaluated under the **same**
`admission_policy_version` (`2026-08-10.r2.oraclenet-secfresh`) and the same
`capability_map_digest` as the ALLOW. A system that refuses under one policy
and approves under another would be uncheckable; this pins both cases to one
committed policy state.

**What this adds up to:** the DENY shows the chain refusing — before
execution, with zero execution-side deltas, under the same committed policy,
with the mismatch rule recomputable from public data, and with the refusal
itself landing in an append-only store. Payment was never involved, and the
document proves it cannot even claim otherwise.
