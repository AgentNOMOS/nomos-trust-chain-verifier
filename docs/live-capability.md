# The live paid capability

> Optional and paid. Nothing in this repository requires calling it; the
> offline vectors prove the same bindings for free.

## Facts

| Field | Value |
|---|---|
| Capability | `nomos_full_chain_verification` |
| Invocation | `POST https://tooloracle.io/v2/nomos_full_chain_verification` |
| Protocol | x402 (HTTP 402 payment-challenge flow) |
| Price | $0.001 USDC (atomic amount `1000`) |
| Network | Base Mainnet, `eip155:8453` |
| Underlying safe action | one governed, harmless, read-only registry-statistics read (no side effects; only append-only evidence stores grow) |
| Receipt | Ed25519-signed, kid published in the public JWKS `https://feedoracle.io/.well-known/nomos-execution-jwks.json` |
| Settlement semantics | **inbound supported = true; unrestricted autonomous outbound = false** (machine-readable on the discovery surfaces). Bounded outbound Virtuals ACP purchases do occur — see the separate ACP purchase-receipt family. |

## The flow you will experience

1. `POST` the endpoint without payment → **HTTP 402** with x402 payment
   requirements (price, asset, network, pay-to).
2. Construct and sign the x402 payment payload with **your** wallet — NOMOS
   never holds or spends your keys, and has no authority over your wallet.
   (AgentNOMOS does hold its own bounded Virtuals ACP agent wallet; that is a
   separate surface and is never used to spend yours.)
3. Retry with the payment header → the Trust Chain runs: intent bound, offer
   matched, security evidence checked, authorization decided, execution
   performed, receipt signed, settlement confirmed, outcome recorded.
4. The response carries the execution result and the signed receipt material;
   verify the receipt against the public JWKS exactly as
   [`verification.md`](verification.md) describes (same canonical-JSON rules,
   same signing domain `nomos.execution.receipt.v1`).

## Discovery surfaces (machine-readable, all public GET)

- A2A agent card: `https://agentnomos.com/.well-known/agent-card.json` (authoritative mirror on `agentnomos.network`)
- x402 manifest: `https://tooloracle.io/.well-known/x402`
- Capabilities manifest: `https://agentnomos.com/.well-known/nomos-capabilities.json`
- AI catalog: `https://agentnomos.com/.well-known/ai-catalog.json`
- OpenAPI (canonical): `https://tooloracle.io/openapi.json` (also at `/.well-known/openapi.json`)
- Reproducibility index: `https://agentnomos.com/.well-known/nomos-reproducibility.json`

## Honest expectations

- Paying $0.001 buys one governed read and its signed evidence. It does not
  buy access to internal systems, and a mismatch between your requested
  capability and the route's capability is refused (HTTP 403,
  `TASK_FIT_MISMATCH`) *before* execution — a refusal produces evidence too
  (see the DENY walkthrough).
- A successful settlement proves money moved. The receipt binding — not the
  payment — is what ties the money to the specific authorized execution.
- Boundary, verbatim: *NOMOS proves continuity from the represented intent
  onward. It does not prove that the represented intent was the correct
  interpretation of the human's underlying meaning.*
