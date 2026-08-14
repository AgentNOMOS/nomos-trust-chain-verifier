# Claim boundary

Everything in this repository and everything AgentNOMOS states publicly about
the Trust Chain sits under one ceiling: **execution-bound proof**. This page is
normative for our own wording; if you find us exceeding it anywhere, that is a
reportable bug ([SECURITY.md](../SECURITY.md)).

## The boundary, verbatim

> NOMOS proves continuity from the represented intent onward. It does not
> prove that the represented intent was the correct interpretation of the
> human's underlying meaning.

## What we claim

1. **Publicly testable continuity.** AgentNOMOS provides publicly testable
   continuity from represented intent through authorization and execution to a
   signed, verifiable receipt and resulting outcome.
2. **A live paid capability exists.** `POST
   https://tooloracle.io/v2/nomos_full_chain_verification`, $0.001 USDC,
   settled on Base Mainnet (`eip155:8453`), invoked via x402.
3. **Offline re-verification.** Anyone can re-verify the published reference
   evidence with the stateless verifier in this repository: 21 deterministic
   checks including the Ed25519 receipt signature against a public JWKS.
4. **Signed receipts.** Every execution produces an Ed25519-signed receipt
   verifiable against the public JWKS.
5. **Settlement direction.** Inbound paid settlement is supported. AgentNOMOS does
   not hold **unrestricted** autonomous outbound-wallet authority. For Virtuals ACP,
   outbound actions are constrained by an operator-selected ACP-specific signer policy
   and the funds available to the agent wallet; individual purchase runs can
   additionally be bounded by operator-defined provider, offering and value
   constraints. Once those conditions are established, permitted ACP transactions can
   execute without a per-transaction human approval prompt.
6. **Refusal evidence.** The public bundle includes a real production DENY
   (HTTP 403, `TASK_FIT_MISMATCH`) in which only the append-only refusal store
   advanced and every execution counter stayed at zero.
7. **Protocol composition.** NOMOS composes with A2A (discovery), x402 (paid
   invocation; x402 already defines offer/receipt concepts — NOMOS did not
   invent them), MCP (metadata, not paid invocation), with mappings toward AP2
   and ERC-8004. See [`protocol-mapping.md`](protocol-mapping.md).
8. **Self-test honesty.** The reference ALLOW was our own authorized $0.001
   canary purchase (2026-08-10, payer class `KNOWN_CANARY`). It is machinery
   evidence, not adoption evidence.

## What we do not claim

- **No independent external proof — yet.** No party outside our control has
  (as of this repository's release) performed and published an uncontrolled
  verification. We invite exactly that and will link results, pass or fail.
- **No semantic-alignment proof.** See the boundary above.
- **No full policy reproducibility by outsiders.** The internal policy
  configuration is not public. You can verify its version and digest
  commitments and recompute the published decision rules; you cannot re-run
  the policy. The verifier labels these classes explicitly.
- **No _unrestricted_ autonomous outbound-wallet authority**, and no implication of it.
  Bounded outbound Virtuals ACP purchases do occur; they are evidenced under the separate
  `nomos.acp.purchase.receipt.v1` family. The technical controls are the ACP-specific signer
  policy, the available wallet balance and the ACP contract scope; the provider, offering and
  value ceiling of a given run are operator-defined and are **not** platform-enforced.
- **No agent attribution from traffic.** We never present an IP address, user
  agent or wallet as proof that a request came from an "AI agent", and never
  present unattributed traffic as buyers.
- **No firsts and no completeness superlatives.** We do not claim to be the
  first, the only, or "complete", and we do not claim to have invented signed
  offers or receipts.
- **Payment is not authorization.** A settlement proves money moved. It does
  not prove the action was authorized or correctly executed — providing that
  distinction is the point of the receipt binding, not a property of payment.
- **No certification or endorsement.** Mappings to OWASP categories or
  protocol specifications are our own analysis, not certification, and imply
  no endorsement by those projects.
- **No adoption claims.** Current externally-originated paid usage: zero, and
  we say so.

## Verifiability classes (used by the verifier output)

| Class | Meaning |
|---|---|
| `CRYPTOGRAPHICALLY_VERIFIABLE` | Provable with public keys or public-chain data |
| `DETERMINISTICALLY_RECOMPUTABLE` | A digest or rule recomputable bit-exactly from published documents |
| `EVIDENCE_INSPECTABLE_ONLY` | Operator-attested store evidence; consistency-checkable, **not** independently re-derivable |

A PASS on an `EVIDENCE_INSPECTABLE_ONLY` check must never be quoted as
independent proof of that item.
