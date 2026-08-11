# Independent verification report — nomos-trust-chain-verifier

> Fill this in and post it as a GitHub Discussion (category: Verification
> Reports) or an issue. PASS and FAIL reports are equally welcome and will be
> linked equally. Publishing this report must not disclose any payer identity
> other than your own without that party's consent.

## 1. Who is verifying
- Name/handle (or "anonymous"):
- Affiliation (optional):
- Relationship to FeedOracle/AgentNOMOS: [ ] none [ ] prior contact [ ] other: ___
  (Reports from parties with no relationship are what makes verification
  *independent*; others are still valuable as external tests.)

## 2. What was tested
- [ ] Offline vectors (`tests/run_vectors.py`)
- [ ] Direct core-verifier run on positive vectors
- [ ] Re-fetch of published artifacts from canonical URLs + byte comparison
- [ ] Settlement transaction inspected on a public Base explorer
- [ ] Own tamper attempts (describe below)
- [ ] Live paid route ($0.001 — optional)
- Environment (OS, Python version, `cryptography` installed y/n):

## 3. Results
| Test | Result (PASS/FAIL/NOT_RUN) | Notes |
|---|---|---|
| Offline harness exit code | | expected 0 |
| Core verifier on positive vectors | | expected 21/21, exit 0 |
| Tampered vectors rejected | | expected exit 1 each |
| Artifact bytes match canonical URLs | | sha256 both sides |
| Settlement tx on-chain | | tx hash, explorer link |
| Live route (if exercised) | | 402 challenge? settlement? receipt verified? |

## 4. Deviations / anomalies
(Anything that did not match the documented expected output — verbatim output please.)

## 5. Verdict in your own words
(One paragraph. You are not asked to endorse anything — only to state what you
observed. "Everything reproduced" and "check X failed on my machine" are both
useful verdicts.)

## 6. Consent
- [ ] I consent to this report being linked/quoted from the repository README.
