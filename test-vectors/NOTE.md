# About these vectors

## positive/
Byte-identical copies of published public artifacts (verify against the live
URLs any time):
- `allow-reference.json` ← https://agentnomos.com/proof/full-chain/allow-reference.json
- `deny-reference.json`  ← https://agentnomos.com/proof/full-chain/deny-reference.json
- `jwks.json`            ← https://feedoracle.io/.well-known/nomos-execution-jwks.json

**On the payer address in the ALLOW vector:** `payment.payer`
(0x02a1d1dd…1d0a21, `payer_class: KNOWN_CANARY`) is the operator's **own
self-test canary wallet**, published under seal on 2026-08-11 as part of the
reference evidence. It is not a third party, not a customer, and not private
data. No other payer appears anywhere in this repository. The reference
transaction demonstrates the machinery, not adoption.

## tampered/
Derived deterministically from the positive ALLOW by
`generate_tampered.py`; each case changes exactly the bytes it claims to
change — see `DIGESTS.md` for the before/after fragments and sha256 of every
file. Expected verifier behavior is asserted by `../tests/run_vectors.py`.

Never edit any vector by hand. Regenerate tampered vectors only via the
script; replace positive vectors only wholesale from the published URLs.
