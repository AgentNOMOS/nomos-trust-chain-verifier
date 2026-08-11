# Tampered-vector digest ledger

Generated deterministically by `generate_tampered.py` from
`positive/allow-reference.json`. Every case changes the bytes it
claims to change; the positive vector is never modified.

| file | changed bytes | fragment before | fragment after | sha256 (tampered) |
|---|---|---|---|---|
| `tampered-receipt-signature.json` | receipt.document.signature.value (last non-padding b64 char flipped) | `GmncAQ==` | `GmncAA==` | `867e766b1264cf2d258814bb9e3e620ec07bb11a17c463290eb27baf07dc1860` |
| `tampered-intent.json` | request.intent_document.purpose ('cn=accept' -> 'cn=reject'), digest NOT recomputed | `cn=accept` | `cn=reject` | `9451bca2062fb00ee4f60ad51df4f73a846f81640d3bc2401683ead8cd31d819` |
| `tampered-capability.json` | request.intent_document.requested_capability STATS_READ -> EXPORT_READ, digest NOT recomputed | `RWA_REGISTRY_STATS_READ` | `RWA_REGISTRY_EXPORT_READ` | `609a12fad7ac63aa9787a5231bfcd65350efe751dbd026286c6543c47012ae56` |
| `unsupported-schema-version.json` | top-level schema v1 -> v99 (only occurrence outside intent_document) | `allow_reference.v1` | `allow_reference.v99` | `f88642ffe1edaf0801d0f81e76a8b21ac0e2064a56cc6fe28b5acaf9494f5de1` |

sha256 of the untouched positive vector: `c033a94dde693f550ee1f487e0458bface2f716cc58a095c85ece98f94ee78e1`
