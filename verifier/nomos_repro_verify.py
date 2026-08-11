#!/usr/bin/env python3
"""nomos_repro_verify.py — stateless verifier for the AgentNOMOS public
reproducibility references (vendor schemas nomos.reproducibility.*.v1).

A stranger agent can run this without asking anyone. From PUBLIC data only it
verifies:

  ALLOW reference:
    - action digest (= NOMOS intent_digest) recomputes from the embedded intent
    - receipt_digest recomputes from the embedded signed receipt core
    - Ed25519 receipt signature verifies against the PUBLIC JWKS
    - the receipt binds action digest, policy version+digest, security-evidence
      digest, execution id and response hash
    - match_digest recomputes from the embedded chain fields
    - the payment (idem key + payer) is inside the digested action

  DENY reference:
    - action digest recomputes from the refused intent
    - the published mismatch rule recomputes (requested_capability differs from
      the route capability that the ALLOW receipt binds under signature)
    - no settlement is claimed anywhere in the DENY document
    - the refusal layer precedes execution and every pipeline counter delta is 0
      (the append-only refusal store alone grew by exactly 1)

HONEST BOUNDARY (do not over-read a PASS): this verifier does NOT re-evaluate
the full internal NOMOS policy — the policy configuration is not public. Each
check below is labeled with its verifiability class:
  CRYPTO  = CRYPTOGRAPHICALLY_VERIFIABLE   (signature / public-chain evidence)
  RECOMP  = DETERMINISTICALLY_RECOMPUTABLE (sha256 over canonical JSON, rules)
  INSPECT = EVIDENCE_INSPECTABLE_ONLY      (operator-attested store evidence)
INSPECT items are consistency-checked, not independently proven.

Usage:
  python3 nomos_repro_verify.py                       # fetch canonical URLs
  python3 nomos_repro_verify.py --allow A.json --deny D.json --jwks J.json
Dependencies: Python 3 stdlib. The 'cryptography' package is used ONLY for the
Ed25519 check; without it that single check reports NOT_RUN and exit code 2.
Network: only the explicit public URLs below, only for inputs not given
locally. No credentials, no non-public endpoints.
Exit codes: 0 all checks pass · 1 at least one FAIL · 2 pass but Ed25519 NOT_RUN.
"""
import argparse, base64, hashlib, json, sys, urllib.request

ALLOW_URL = "https://agentnomos.com/proof/full-chain/allow-reference.json"
DENY_URL = "https://agentnomos.com/proof/full-chain/deny-reference.json"
JWKS_URL = "https://feedoracle.io/.well-known/nomos-execution-jwks.json"
SIGNING_DOMAIN = b"nomos.execution.receipt.v1"
INTENT_FIELDS = ("schema", "intent_id", "consumer_id", "subject_id",
                 "requested_capability", "requested_action", "route", "method",
                 "purpose", "constraints", "created_at", "expires_at", "nonce")


class _Lex(str):
    """A JSON number kept as its verbatim source lexeme, so re-serialization
    cannot corrupt a digest (e.g. Python would turn 5.0 into 5)."""


def lexeme_parse(text):
    return json.loads(text, parse_float=_Lex, parse_int=_Lex)


def canonical(obj):
    """Byte-parity with json.dumps(obj, sort_keys=True, separators=(',',':'),
    ensure_ascii=False) — the canonical form every NOMOS digest uses."""
    if obj is None:
        return "null"
    if obj is True:
        return "true"
    if obj is False:
        return "false"
    if isinstance(obj, _Lex):
        return str(obj)
    if isinstance(obj, str):
        return json.dumps(obj, ensure_ascii=False)
    if isinstance(obj, (int, float)):
        return json.dumps(obj)
    if isinstance(obj, list):
        return "[" + ",".join(canonical(x) for x in obj) + "]"
    if isinstance(obj, dict):
        return "{" + ",".join(
            json.dumps(k, ensure_ascii=False) + ":" + canonical(obj[k])
            for k in sorted(obj)) + "}"
    raise TypeError(type(obj).__name__)


def digest_of(obj):
    return "sha256:" + hashlib.sha256(canonical(obj).encode("utf-8")).hexdigest()


RESULTS = []


def check(cid, klass, ok, detail=""):
    RESULTS.append((cid, klass, ok))
    state = {True: "PASS", False: "FAIL", None: "NOT_RUN"}[ok]
    print(f"{state:7s} [{klass}] {cid}" + (f" — {detail}" if detail else ""))


def load(arg, url):
    if arg:
        return open(arg, encoding="utf-8").read()
    print(f"fetching {url}")
    with urllib.request.urlopen(url, timeout=30) as r:
        return r.read().decode("utf-8")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--allow"), ap.add_argument("--deny"), ap.add_argument("--jwks")
    a = ap.parse_args()
    allow_raw, deny_raw = load(a.allow, ALLOW_URL), load(a.deny, DENY_URL)
    jwks = json.loads(load(a.jwks, JWKS_URL))
    allow, deny = json.loads(allow_raw), json.loads(deny_raw)
    allow_lex, deny_lex = lexeme_parse(allow_raw), lexeme_parse(deny_raw)

    # ── ALLOW ────────────────────────────────────────────────────────────────
    intent = allow["request"]["intent_document"]
    core = {f: intent[f] for f in INTENT_FIELDS}
    check("allow.intent_digest_recomputes", "RECOMP",
          digest_of(core) == intent["intent_digest"] == allow["request"]["action_digest"],
          allow["request"]["action_digest"])

    rdoc = allow["receipt"]["document"]
    rcore_lex = allow_lex["receipt"]["document"]["receipt"]
    rd = digest_of(rcore_lex)
    check("allow.receipt_digest_recomputes", "RECOMP",
          rd == rdoc["receipt_digest"] == allow["receipt"]["receipt_digest"], rd)

    kid = rdoc["signature"]["kid"]
    raw_key = None
    for k in jwks.get("keys", []):
        if k.get("kid") == kid and k.get("kty") == "OKP" and k.get("crv") == "Ed25519":
            raw_key = base64.urlsafe_b64decode(k["x"] + "=" * (-len(k["x"]) % 4))
    check("allow.kid_in_public_jwks", "CRYPTO", raw_key is not None, kid)
    sig_ok = None
    if raw_key is not None:
        try:
            from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey
            msg = SIGNING_DOMAIN + b"\x00" + canonical(rcore_lex).encode("utf-8")
            try:
                Ed25519PublicKey.from_public_bytes(raw_key).verify(
                    base64.b64decode(rdoc["signature"]["value"]), msg)
                sig_ok = True
            except Exception:
                sig_ok = False
        except ImportError:
            sig_ok = None
    check("allow.ed25519_signature_valid", "CRYPTO", sig_ok,
          "install 'cryptography' to run this check" if sig_ok is None else "")

    r = rdoc["receipt"]
    check("allow.receipt_binds_action_digest", "RECOMP",
          r["intent_binding"]["intent_digest"] == allow["request"]["action_digest"])
    check("allow.receipt_binds_policy", "RECOMP",
          r["policy_version"] == allow["policy"]["admission_policy_version"]
          and r["policy_digest"] == allow["policy"]["admission_policy_digest"])
    check("allow.receipt_binds_security_evidence", "RECOMP",
          r["evidence_digest"] == allow["security_evidence"]["evidence_digest"])
    check("allow.receipt_binds_execution", "RECOMP",
          r["execution_id"] == allow["execution"]["execution_id"]
          and r["state"] == "EXECUTION_COMPLETED")
    check("allow.receipt_binds_response_hash", "RECOMP",
          r["backend"]["response_sha256"] == allow["execution"]["response_sha256"])
    check("allow.receipt_binds_decision", "RECOMP",
          r["decision_id"] == allow["authorization"]["decision_id"]
          and r["decision_digest"] == allow["authorization"]["decision_digest"])

    ib = r["intent_binding"]
    match_core = {"schema": "nomos.intent_offer_match.v1", "match_id": ib["match_id"],
                  "intent_id": ib["intent_id"], "intent_digest": ib["intent_digest"],
                  "offer_id": ib["offer_id"], "offer_digest": ib["offer_digest"],
                  "capability_id": ib["capability_id"], "task_fit": "TASK_FIT_CONFIRMED",
                  "reason_codes": [],
                  "matched_at": None}
    # matched_at is not inside the receipt core; the bundle's match section carries it
    matched_at = (allow.get("match") or {}).get("matched_at")
    md_ok = None
    if matched_at:
        match_core["matched_at"] = matched_at
        md_ok = digest_of(match_core) == ib["match_digest"]
    check("allow.match_digest_recomputes", "RECOMP", md_ok,
          "needs matched_at; bundle omits it — binding still covered by receipt signature"
          if md_ok is None else "")

    purpose = intent["purpose"]
    pay = allow["payment"]
    check("allow.payment_bound_in_action", "RECOMP",
          pay["binding"]["idem_key"] in purpose and pay["payer"].lower() in purpose.lower(),
          "purpose carries idem_key + payer; purpose is inside the digested intent core")
    check("allow.settlement_tx_present", "CRYPTO",
          isinstance(pay["settlement_tx"], str) and pay["settlement_tx"].startswith("0x")
          and len(pay["settlement_tx"]) == 66,
          pay["settlement_tx"] + " — inspect on any public Base (eip155:8453) explorer")
    check("allow.outcome_and_shadow_referenced", "INSPECT",
          bool(allow["outcome"]["outcome_id"]) and bool(allow["governance"]["shadow_reference"]),
          "operator-attested store rows; consistency only")

    # ── DENY ─────────────────────────────────────────────────────────────────
    dintent = deny["request"]["intent_document"]
    dcore = {f: dintent[f] for f in INTENT_FIELDS}
    check("deny.intent_digest_recomputes", "RECOMP",
          digest_of(dcore) == dintent["intent_digest"] == deny["request"]["action_digest"],
          deny["request"]["action_digest"])
    check("deny.rule_recomputes", "RECOMP",
          dintent["requested_capability"] != ib["capability_id"]
          and dintent["route"] == r["route"],
          f'{dintent["requested_capability"]} != signed route capability {ib["capability_id"]}')
    check("deny.refused_before_execution", "RECOMP",
          deny["policy_evaluation"]["decision"] == "REFUSED"
          and deny["policy_evaluation"]["response_body"].get("layer") == "nomos-intent"
          and deny["policy_evaluation"]["http_status"] == 403)
    check("deny.no_settlement_claimed", "RECOMP",
          deny["payment"]["involved"] is False and "settlement_tx" not in json.dumps(deny),
          "no settlement transaction exists or is claimed for this case")
    c = deny["non_execution"]["counters"]
    zero = all(c[k]["delta"] == 0 for k in c if k != "intent_refusal")
    check("deny.counters_zero_delta", "INSPECT",
          zero and c["intent_refusal"]["delta"] == 1,
          "operator-attested: only the append-only refusal store grew (+1)")
    check("deny.non_execution_flags", "RECOMP",
          not any(deny["non_execution"][k] for k in
                  ("execution_created", "settlement_created", "receipt_created",
                   "outcome_created", "admission_decision_created")))
    check("deny.same_policy_as_allow", "RECOMP",
          deny["policy"]["admission_policy_version"] == allow["policy"]["admission_policy_version"]
          and deny["policy"]["capability_map_digest"] == allow["policy"]["capability_map_digest"])

    fails = [x for x in RESULTS if x[2] is False]
    notrun = [x for x in RESULTS if x[2] is None]
    print(f"\n{len(RESULTS)} checks: {sum(1 for x in RESULTS if x[2])} PASS, "
          f"{len(fails)} FAIL, {len(notrun)} NOT_RUN")
    print("Boundary: a full local re-evaluation of the internal NOMOS policy is "
          "NOT possible from public data and is NOT claimed by this verifier.")
    sys.exit(1 if fails else (2 if notrun else 0))


if __name__ == "__main__":
    main()
