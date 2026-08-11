# Security policy

## Reporting a vulnerability

If you find a way to make a tampered bundle verify, a forged receipt pass, an
over-claim in our own wording, or any issue in the live capability's payment
or refusal behavior:

- Email: security@feedoracle.io (see also https://agentnomos.com/.well-known/security.txt)
- Please include: the exact input, expected vs. actual verifier behavior, and
  reproduction steps. Bundles are public — full details in the first mail are fine.
- Do not exercise the live paid route beyond what is needed to demonstrate the
  issue, and do not target other users' data (the capability returns none).

## What to expect

- Acknowledgement target: 3 business days.
- We publish confirmed issues and their fixes in the CHANGELOG; credit given
  if you want it, anonymity respected if you don't.
- **No bug bounty exists.** We do not promise rewards, and this policy is not
  a legal safe-harbor document; good-faith research on the public artifacts
  and the $0.001 route is welcome.

## Scope notes

Findings that only show the documented boundary (e.g. "the policy cannot be
re-run externally", "INSPECT counters are operator-attested") are documented
behavior, not vulnerabilities — but wording that hides that boundary IS a
reportable claim-boundary bug.
