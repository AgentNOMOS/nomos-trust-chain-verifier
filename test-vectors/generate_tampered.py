#!/usr/bin/env python3
"""generate_tampered.py — deterministically derive the tampered test vectors
from the positive ALLOW reference.

Each tampered vector changes exactly the bytes it claims to change and nothing
else. Run from the test-vectors/ directory:

    python3 generate_tampered.py

It rewrites tampered/*.json and prints a before/after digest table (also saved
to DIGESTS.md). The script is pure stdlib, deterministic, offline, read-only
outside this directory, and never touches the positive vectors.

Tamper cases (expected verifier behavior in tests/run_vectors.py):

  tampered-receipt-signature.json  base64 signature value: last byte flipped
                                   -> allow.ed25519_signature_valid FAIL, exit 1
  tampered-intent.json             intent purpose: one character changed
                                   -> allow.intent_digest_recomputes FAIL, exit 1
  tampered-capability.json         intent requested_capability swapped to a
                                   different (real) capability id
                                   -> allow.intent_digest_recomputes FAIL, exit 1
  unsupported-schema-version.json  top-level schema bumped to ...v99
                                   -> verifier/verify_bundle.py wrapper refuses
                                      (UNSUPPORTED_SCHEMA), exit 1. NOTE: the
                                      published v1 core verifier does not gate
                                      on the top-level schema field; see
                                      BLOCKED_PUBLIC_TEST_VECTOR.md for the
                                      honest finding and proposed upstream fix.
"""
import hashlib
import json
import pathlib
import re

HERE = pathlib.Path(__file__).resolve().parent
POS = HERE / "positive" / "allow-reference.json"
OUT = HERE / "tampered"
OUT.mkdir(exist_ok=True)


def sha(b):
    return hashlib.sha256(b).hexdigest()


def write(name, text, changed_desc, before_frag, after_frag):
    p = OUT / name
    p.write_text(text, encoding="utf-8")
    return {
        "file": name,
        "changed": changed_desc,
        "fragment_before": before_frag,
        "fragment_after": after_frag,
        "sha256_positive": sha(POS.read_bytes()),
        "sha256_tampered": sha(text.encode("utf-8")),
    }


def main():
    raw = POS.read_text(encoding="utf-8")
    doc = json.loads(raw)
    rows = []

    # 1) tampered-receipt-signature: flip the last non-padding character of the
    #    base64 signature value (text-level replace of the exact unique string).
    sig = doc["receipt"]["document"]["signature"]["value"]
    i = max(k for k, ch in enumerate(sig) if ch != "=")
    flipped = sig[:i] + ("A" if sig[i] != "A" else "B") + sig[i + 1:]
    assert flipped != sig and raw.count(sig) == 1
    t1 = raw.replace(sig, flipped)
    assert t1 != raw
    rows.append(write("tampered-receipt-signature.json", t1,
                      "receipt.document.signature.value (last non-padding b64 char flipped)",
                      sig[-8:], flipped[-8:]))

    # 2) tampered-intent: change one character of the digested intent purpose
    #    WITHOUT recomputing intent_digest -> digest check must fail.
    purpose = doc["request"]["intent_document"]["purpose"]
    tampered_purpose = purpose.replace("cn=accept", "cn=reject")
    assert tampered_purpose != purpose
    t2 = raw.replace(json.dumps(purpose, ensure_ascii=False)[1:-1],
                     json.dumps(tampered_purpose, ensure_ascii=False)[1:-1])
    assert t2 != raw
    rows.append(write("tampered-intent.json", t2,
                      "request.intent_document.purpose ('cn=accept' -> 'cn=reject'), digest NOT recomputed",
                      "cn=accept", "cn=reject"))

    # 3) tampered-capability: swap the digested requested_capability to another
    #    real capability id (the one the production DENY refused), digest NOT
    #    recomputed -> digest check must fail.
    t3 = raw.replace('"requested_capability": "RWA_REGISTRY_STATS_READ"',
                     '"requested_capability": "RWA_REGISTRY_EXPORT_READ"')
    assert t3 != raw
    rows.append(write("tampered-capability.json", t3,
                      "request.intent_document.requested_capability STATS_READ -> EXPORT_READ, digest NOT recomputed",
                      "RWA_REGISTRY_STATS_READ", "RWA_REGISTRY_EXPORT_READ"))

    # 4) unsupported-schema-version: bump ONLY the top-level schema id.
    t4 = raw.replace('"schema": "nomos.reproducibility.allow_reference.v1"',
                     '"schema": "nomos.reproducibility.allow_reference.v99"', 1)
    assert t4 != raw
    rows.append(write("unsupported-schema-version.json", t4,
                      "top-level schema v1 -> v99 (only occurrence outside intent_document)",
                      "allow_reference.v1", "allow_reference.v99"))

    # DIGESTS.md
    lines = ["# Tampered-vector digest ledger",
             "",
             "Generated deterministically by `generate_tampered.py` from",
             "`positive/allow-reference.json`. Every case changes the bytes it",
             "claims to change; the positive vector is never modified.",
             "",
             "| file | changed bytes | fragment before | fragment after | sha256 (tampered) |",
             "|---|---|---|---|---|"]
    for r in rows:
        lines.append(f"| `{r['file']}` | {r['changed']} | `{r['fragment_before']}` | `{r['fragment_after']}` | `{r['sha256_tampered']}` |")
    lines += ["", f"sha256 of the untouched positive vector: `{rows[0]['sha256_positive']}`", ""]
    (HERE / "DIGESTS.md").write_text("\n".join(lines), encoding="utf-8")
    for r in rows:
        print(f"{r['file']}: {r['changed']}")
        print(f"  positive {r['sha256_positive'][:16]}...  tampered {r['sha256_tampered'][:16]}...")


if __name__ == "__main__":
    main()
