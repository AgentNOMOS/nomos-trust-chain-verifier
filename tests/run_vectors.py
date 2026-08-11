#!/usr/bin/env python3
"""run_vectors.py — offline test harness for the NOMOS public verifier.

Runs the published core verifier (and the fail-closed wrapper) against every
vector in ../test-vectors/ and asserts the exact expected behavior:

  positive vectors            core verifier exit 0, "21 checks: 21 PASS"
  tampered-receipt-signature  core exit 1, allow.ed25519_signature_valid FAIL
  tampered-intent             core exit 1, allow.intent_digest_recomputes FAIL
  tampered-capability         core exit 1, allow.intent_digest_recomputes FAIL
  unsupported-schema-version  wrapper exit 1, UNSUPPORTED_SCHEMA
                              (also records the core verifier's v1 behavior on
                               this vector — exit 0 — as a documented finding,
                               NOT a pass/fail assertion of this suite)

Entirely offline: every input is a local file; the verifier is invoked with
explicit --allow/--deny/--jwks so it never fetches. No network, no wallet, no
signing, no production contact. Deterministic: run it twice, outputs are
byte-identical.

Usage:  python3 tests/run_vectors.py        (from the repository root)
Exit:   0 all expectations met · 1 otherwise
"""
import pathlib
import subprocess
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
V = ROOT / "verifier" / "nomos_repro_verify.py"
W = ROOT / "verifier" / "verify_bundle.py"
TV = ROOT / "test-vectors"
ALLOW = TV / "positive" / "allow-reference.json"
DENY = TV / "positive" / "deny-reference.json"
JWKS = TV / "positive" / "jwks.json"

failures = []


def run(tool, allow):
    p = subprocess.run(
        [sys.executable, str(tool), "--allow", str(allow),
         "--deny", str(DENY), "--jwks", str(JWKS)],
        capture_output=True, text=True)
    return p.returncode, p.stdout + p.stderr


def expect(name, cond, detail=""):
    state = "PASS" if cond else "FAIL"
    print(f"{state}  {name}" + (f" — {detail}" if detail else ""))
    if not cond:
        failures.append(name)


def main():
    # 1) positive, core verifier
    rc, out = run(V, ALLOW)
    expect("positive.core.exit0", rc == 0, f"exit={rc}")
    expect("positive.core.21of21", "21 checks: 21 PASS, 0 FAIL, 0 NOT_RUN" in out)

    # 2) positive, wrapper (schema gate + delegation)
    rc, out = run(W, ALLOW)
    expect("positive.wrapper.exit0", rc == 0, f"exit={rc}")
    expect("positive.wrapper.gate_pass", "allow.schema_supported" in out)

    # 3) tampered receipt signature -> Ed25519 FAIL
    rc, out = run(V, TV / "tampered" / "tampered-receipt-signature.json")
    expect("tampered-signature.exit1", rc == 1, f"exit={rc}")
    expect("tampered-signature.ed25519_fails",
           any(l.startswith("FAIL") and "allow.ed25519_signature_valid" in l
               for l in out.splitlines()),
           "expected allow.ed25519_signature_valid to FAIL")

    # 4) tampered intent -> intent digest FAIL
    rc, out = run(V, TV / "tampered" / "tampered-intent.json")
    expect("tampered-intent.exit1", rc == 1, f"exit={rc}")
    expect("tampered-intent.digest_fails",
           any(l.startswith("FAIL") and "allow.intent_digest_recomputes" in l
               for l in out.splitlines()))

    # 5) tampered capability -> intent digest FAIL
    rc, out = run(V, TV / "tampered" / "tampered-capability.json")
    expect("tampered-capability.exit1", rc == 1, f"exit={rc}")
    expect("tampered-capability.digest_fails",
           any(l.startswith("FAIL") and "allow.intent_digest_recomputes" in l
               for l in out.splitlines()))

    # 6) unsupported schema -> wrapper refuses fail-closed
    rc, out = run(W, TV / "tampered" / "unsupported-schema-version.json")
    expect("unsupported-schema.wrapper.exit1", rc == 1, f"exit={rc}")
    expect("unsupported-schema.wrapper.reason", "UNSUPPORTED_SCHEMA" in out)

    # 6b) documented finding (recorded, not asserted): core v1 has no top-level
    #     schema gate. We print its actual behavior so regressions are visible.
    rc, _ = run(V, TV / "tampered" / "unsupported-schema-version.json")
    print(f"NOTE  core-verifier-v1 on unsupported-schema vector: exit={rc} "
          "(v1 does not gate the top-level schema field; wrapper does — "
          "proposed as upstream v1.1 change)")

    print(f"\n{len(failures)} expectation failures"
          + (f": {failures}" if failures else " — ALL EXPECTATIONS MET"))
    sys.exit(1 if failures else 0)


if __name__ == "__main__":
    main()
