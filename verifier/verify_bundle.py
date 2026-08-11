#!/usr/bin/env python3
"""verify_bundle.py — fail-closed wrapper around the published NOMOS verifier.

The published `nomos_repro_verify.py` (copied verbatim into this directory) is
the canonical 21-check verifier. This wrapper adds ONE gate the v1 core does
not perform itself: it refuses to verify a bundle whose top-level `schema`
field is not an exactly supported version, and it refuses non-object or
unparseable JSON inputs. Everything else is delegated unchanged.

Why a wrapper instead of editing the verifier: the core verifier is a
published, digest-referenced artifact; changing our local copy would silently
diverge from what agentnomos.com serves. The schema gate is proposed upstream
as a v1.1 change (see BLOCKED_PUBLIC_TEST_VECTOR.md in the release-candidate
root / the repository CHANGELOG).

Usage (offline):
  python3 verify_bundle.py --allow A.json --deny D.json --jwks J.json

Exit codes: 0 all checks pass · 1 FAIL (including UNSUPPORTED_SCHEMA and
malformed input) · 2 pass but Ed25519 NOT_RUN (cryptography not installed).
"""
import argparse
import json
import runpy
import sys

SUPPORTED = {
    "allow": {"nomos.reproducibility.allow_reference.v1"},
    "deny": {"nomos.reproducibility.deny_reference.v1"},
}


def gate(path, kind):
    try:
        with open(path, encoding="utf-8") as f:
            doc = json.load(f)
    except (OSError, ValueError) as e:
        print(f"FAIL    [GATE] {kind}.parseable — {e}")
        sys.exit(1)
    if not isinstance(doc, dict):
        print(f"FAIL    [GATE] {kind}.is_object — top-level JSON must be an object")
        sys.exit(1)
    schema = doc.get("schema")
    if schema not in SUPPORTED[kind]:
        print(f"FAIL    [GATE] {kind}.schema_supported — UNSUPPORTED_SCHEMA "
              f"{schema!r} not in {sorted(SUPPORTED[kind])}")
        sys.exit(1)
    print(f"PASS    [GATE] {kind}.schema_supported — {schema}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--allow", required=True)
    ap.add_argument("--deny", required=True)
    ap.add_argument("--jwks", required=True)
    a = ap.parse_args()
    gate(a.allow, "allow")
    gate(a.deny, "deny")
    sys.argv = ["nomos_repro_verify.py",
                "--allow", a.allow, "--deny", a.deny, "--jwks", a.jwks]
    runpy.run_path(__file__.rsplit("/", 1)[0] + "/nomos_repro_verify.py",
                   run_name="__main__")


if __name__ == "__main__":
    main()
