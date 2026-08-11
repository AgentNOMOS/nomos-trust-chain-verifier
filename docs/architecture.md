# Architecture — the eleven-stage NOMOS Trust Chain (S0–S10)

The canonical NOMOS Trust Chain is **eleven stages, S0–S10**. (Earlier public
material sometimes showed a twelve-layer diagram; that architecture is
superseded and is not how the live system is described.)

One coherent model, from the outside in:

```
        discovery (A2A / catalogs)          paid invocation (x402)
                 │                                   │
                 ▼                                   ▼
┌──────────────────────────────────────────────────────────────────────┐
│                    NOMOS Trust Chain  (S0 … S10)                     │
│                                                                      │
│  represented intent ──► capability selection ──► offer / match       │
│        │                                            │                │
│        ▼                                            ▼                │
│  current security evidence ──► authorization decision (fail-closed)  │
│        │                            │ ALLOW              │ DENY      │
│        ▼                            ▼                    ▼           │
│   evidence freshness         governed execution     signed refusal   │
│   gates the decision              │                 evidence, zero   │
│                                   ▼                 execution deltas │
│                        Ed25519-signed receipt                        │
│                    (binds intent digest, policy                      │
│                     version+digest, evidence digest,                 │
│                     execution id, response hash,                     │
│                     decision id)                                     │
│                                   │                                  │
│                                   ▼                                  │
│                 outcome record ──► governance shadow                 │
└──────────────────────────────────────────────────────────────────────┘
                 │
                 ▼
    public reference evidence + stateless verifier (this repository)
```

## What each hop binds

The signed receipt is the load-bearing artifact. Its core carries, under one
Ed25519 signature (domain-separated, `nomos.execution.receipt.v1`):

| Bound field | Meaning |
|---|---|
| `intent_binding.intent_digest` | sha256 over the canonical intent core — the represented intent, including capability, route, method, purpose, constraints, validity window, nonce |
| `intent_binding.offer_id` / `offer_digest` / `match_digest` | which offer the intent was matched to, and the match itself |
| `policy_version`, `policy_digest` | which admission policy decided |
| `evidence_digest` | the security-evidence snapshot current at decision time |
| `decision_id`, `decision_digest` | the authorization decision instance |
| `execution_id`, `state` | the actual execution (`EXECUTION_COMPLETED`) |
| `backend.response_sha256` | hash of what was actually returned |

The payment is bound *inside* the digested intent (idempotency key and payer
appear in the intent's `purpose`, which is part of the digest) — so the
settlement cannot be re-attached to a different action after the fact.

## Refusals are first-class

A DENY produces evidence with the same seriousness as an ALLOW: the refused
intent's digest recomputes, the published mismatch rule recomputes, no
settlement is claimed anywhere, and every execution counter shows zero delta
while only the append-only refusal store grows by exactly one. See
[`../examples/deny/WALKTHROUGH.md`](../examples/deny/WALKTHROUGH.md).

## What is deliberately not in this diagram

Internal service names, hosts, ports and store layouts are internal. The public
claim surface is exactly what the verifier can check plus what the published
documents state; see [`claim-boundary.md`](claim-boundary.md) and the
verifiability classes in [`verification.md`](verification.md).
