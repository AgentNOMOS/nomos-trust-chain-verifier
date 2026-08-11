# Threat model — what an attacker gains, and what they cannot

Scope: the public evidence surface in this repository (reference bundles,
verifier, JWKS) and the claims built on it. The live service's internal threat
model is out of scope here; internal controls are not enumerated publicly.

## Assets

1. The Ed25519 receipt signature and its public JWKS.
2. The digest bindings (intent, offer/match, policy, security evidence,
   decision, execution, response hash).
3. The published ALLOW/DENY reference documents.
4. The claim boundary itself (over-claiming is a reputational attack surface —
   ours or an impersonator's).

## Attacks the verifier is designed to catch (and tests prove it catches)

| Attack | Mechanism | Caught by | Test vector |
|---|---|---|---|
| **Receipt forgery** — alter or re-sign a receipt without the private key | Ed25519 verify against the public JWKS over the domain-separated canonical receipt core | `allow.ed25519_signature_valid` | `tampered-receipt-signature.json` → FAIL, exit 1 |
| **Intent substitution** — change what was "asked for" after the fact | Intent digest recomputation over the fixed intent core field set | `allow.intent_digest_recomputes` | `tampered-intent.json` → FAIL, exit 1 |
| **Capability swap** — claim the paid action was a different capability | Capability id is inside the digested intent core; receipt binds the match | `allow.intent_digest_recomputes`, receipt binding checks | `tampered-capability.json` → FAIL, exit 1 |
| **Binding-stripping** — keep the signature but detach receipt from decision/evidence/execution | Receipt-core equality checks against every bundle section (policy, evidence digest, decision id/digest, execution id, response hash) | six `allow.receipt_binds_*` checks | any single-field edit breaks either a digest or a binding check |
| **Payment re-attachment** — reuse a real settlement for a different action | Idempotency key + payer are inside the digested intent `purpose` | `allow.payment_bound_in_action` | covered by intent tamper |
| **Phantom settlement on a refusal** — imply a DENY was paid | Whole-document scan: no `settlement_tx` may exist in the DENY; `payment.involved=false` | `deny.no_settlement_claimed` | structural |
| **Silent execution behind a refusal** | Non-execution flags and zero counter deltas (see honesty note below) | `deny.counters_zero_delta`, `deny.non_execution_flags` | structural |
| **Schema-version smuggling** — feed a future/unknown bundle shape to an old verifier | Fail-closed schema gate | wrapper `verify_bundle.py` (`UNSUPPORTED_SCHEMA`) | `unsupported-schema-version.json` → wrapper exit 1. **Honest finding:** the published v1 core verifier does not gate the top-level schema field itself; the gate lives in the wrapper and is proposed upstream (see CHANGELOG) |

## Attacks outside the verifier's power — stated, not hidden

- **Stale or replayed security evidence.** The receipt binds an
  `evidence_digest`; the verifier proves the receipt committed to *some*
  evidence snapshot and that the bundle's copy matches. Whether that snapshot
  was *fresh at decision time* is enforced inside the live system (fail-closed
  freshness gates) and is `EVIDENCE_INSPECTABLE_ONLY` from the outside. An
  offline verifier cannot re-derive it, and we do not claim it can.
- **Replay of the whole bundle.** The reference bundles are historical, sealed
  fixtures of real dated events. Re-verifying them proves those events'
  internal consistency — it does not prove the live system's current state.
  Intent documents carry `expires_at` and a nonce, enforced at admission time
  in production; the offline verifier does not wall-clock-check expiry of a
  historical fixture (see `BLOCKED_PUBLIC_TEST_VECTOR` notes in the release
  candidate for why no freshness-failure vector exists).
- **Operator-attested counters.** Store counter deltas (`INSPECT` class) come
  from the operator's stores. They are consistency-checked, not independently
  re-derivable. An operator lying about counters is detectable only by
  independent vantage or store audit — which is exactly why we invite
  uncontrolled external verification.
- **Semantic misrepresentation upstream of NOMOS.** If the represented intent
  itself mis-states what the human wanted, every check can pass. Boundary,
  verbatim: *NOMOS proves continuity from the represented intent onward. It
  does not prove that the represented intent was the correct interpretation of
  the human's underlying meaning.*
- **Key compromise.** If the Ed25519 receipt private key leaked, an attacker
  could sign fake receipts that verify. Mitigations (key custody, rotation)
  are internal; the public JWKS is the rotation surface callers must track.

## What an attacker does NOT gain from this repository

No credentials, no private keys, no internal hostnames/ports/paths, no
non-public payer data (the only payer shown is the operator's own published
canary address), no way to trigger execution (the verifier cannot call
production), and no wallet interaction of any kind.
