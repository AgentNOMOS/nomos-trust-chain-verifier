# Protocol mapping — how NOMOS composes (not competes)

NOMOS is not a payment protocol, not a discovery protocol, and not a transport.
It is the binding layer across represented intent, capability, offer, security
evidence, authorization, execution, signed receipt, outcome and governance
context. Existing protocols carry the pieces; none of the mappings below imply
endorsement by those projects, and several of the concepts (notably offers and
receipts) **predate NOMOS** in those protocols.

| Protocol | Role in the NOMOS composition | Current, honest status |
|---|---|---|
| **A2A** | Discovery. The capability is announced in A2A agent cards (`https://agentnomos.com/.well-known/agent-card.json`, mirrored on agentnomos.network) with a vendor extension (`nomos-x402-invocation-v1`) telling agents that invocation happens over paid x402 HTTP, not an A2A task. | Cards served against A2A **0.3.x** endpoint semantics — stated as-is, not inflated |
| **x402** | Paid invocation. `POST https://tooloracle.io/v2/nomos_full_chain_verification` returns HTTP 402 with payment requirements; a paid retry settles $0.001 USDC on Base (`eip155:8453`). x402 already defines offer/receipt concepts; NOMOS adds the cross-binding to intent, security evidence, authorization, execution and outcome, and publishes an offline verifier for it. | Live; inbound settlement only |
| **MCP** | Metadata/interoperability surface (`mcp-server.json`, MCP spec rev 2024-11-05). **MCP is deliberately not declared as a paid invocation path** — an MCP client should not discover a way to spend money there. | Metadata only |
| **AP2** | Mandate mapping. AP2's cart/payment mandates address user-side authorization of a purchase; the NOMOS receipt is a seller-side execution-bound evidence object. The natural join: an AP2 mandate identifier can travel inside the NOMOS intent (and thus inside the digest), giving a mandate an execution-bound counterpart. The AP2 extension is declared on the agent card. | Mapping/analysis; no AP2 org endorsement |
| **XRPL** | Anchoring history. Earlier NOMOS evidence layers anchored evidence digests via XRPL; the current public reference bundle does not depend on XRPL to verify. | Historical/adjacent |
| **ERC-8004** | Complementary identity/validation registries. ERC-8004 can identify an agent and publish validation signals; NOMOS can provide the execution-bound evidence object that a validator evaluates or publishes. | Analysis; no endorsement |
| **Hedera (historical demo)** | A 2026 testnet demo (`nomos-governed-x402-hedera`) bound a governed x402 payment on Hedera testnet with quote-id-in-memo binding and HCS digest anchoring. Testnet only; distinct from the live Base-mainnet capability. | Historical, explicitly dated |

## The one-sentence division of labor

- **x402 / settlement rails** prove *money moved*.
- **A2A / catalogs** prove *the capability was discoverable*.
- **NOMOS** proves *continuity from the represented intent through
  authorization and execution to a signed receipt and outcome* — and publishes
  the material to re-check that binding offline.

What no layer here proves: that the represented intent was the correct
interpretation of the human's underlying meaning. See
[`claim-boundary.md`](claim-boundary.md).
