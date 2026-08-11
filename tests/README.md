# tests/

`run_vectors.py` — offline harness, stdlib only. 12 expectations:
positive vectors pass core (exit 0, 21/21) and wrapper; each tampered vector
fails with the exact expected check; the unsupported-schema vector is refused
by the wrapper fail-closed. Deterministic: two consecutive runs produce
byte-identical output (see the release candidate's TEST_RESULTS.txt).

Run from the repository root:

    python3 tests/run_vectors.py     # exit 0 = all expectations met
