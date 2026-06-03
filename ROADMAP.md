# spdaot Roadmap

## Phase 1 — Foundation and safety

- [x] Modernize core Python behavior (`TypeError` handling, coefficient checks, empty-word scale semantics).
- [x] Add `config.isolated()` and strengthen state lifecycle controls.
- [x] Remove implicit global state mutation from differential helpers.

## Phase 2 — Mathematical correctness layer

- [x] Add first-class `spdaot.correctness` checks:
  - normal-form idempotence
  - relation consistency and loop detection
  - degree support signatures
  - aggregate audit runners
- [x] Add regression tests for success/failure cases in correctness APIs.
- [x] Add a **mathematical correctness mechanism** with explicit invariants and
  graded-algebraic guarantees:
  - [x] Establish a canonical invariants contract for every computed `Element`:
    1. `normalize(normalize(x)) == normalize(x)` (idempotence)
    2. grading support (`degree -> total coefficient`) is stable under simplification
    3. normalization failures/cycles are surfaced as explicit exceptions
  - [x] Add differential consistency checks for odd operators:
    - `d_i(d_i(x)) == 0` (nilpotence),
    - braided Leibniz rule compatibility on sampled polynomial families.
  - [x] Add one-step local-confluence and critical-pair checks to detect rewrite
    divergence where two redexes overlap.
  - [x] Add theorem checks against explicit algebraic ground truths (e.g. odd
    skew-commutation identities) and cross-validate with `check_relation_system`.
  - [x] Add a repeatable audit workflow:
    1. define test fixtures that call `run_audit(...)`/`assert_audit(...)`
    2. require `assert_audit(...)` for any PR that changes rewrites, differentials,
       grading, or parser behavior
    3. track covered identities in `THEOREM_INDEX.md` as a review artifact
    4. keep `pytest` as the release gate for all phase-2 checks

## Phase 2.1 — Mathematical correctness rollout checklist

- [x] Create a canonical audit contract for expressions (`Element` and relation-level checks) in `spdaot.correctness`.
- [x] Add a CI-like pre-merge audit script that runs `tests/test_mathematical_correctness.py` (`pytest` job + dedicated job in CI workflow).
- [x] Add explicit failure fixtures for non-confluent relation sets and non-nilpotent differentials.
- [x] Add randomized bounded sampling for larger random words to stress-constrain confluence and invariants.
- [x] Add performance guardrails for `assert_audit(...)` / `run_audit(...)` so large audits remain bounded in CI.

## Phase 3 — Tooling and delivery

- [x] Modernize packaging metadata and tool configuration in `pyproject.toml`.
- [x] Expand regression tests for state isolation and safety guarantees.
- [x] Implement a fuller `S_n` action on `S_1(V)` via `sn_action(...)` and adjacent-word helper.
- [x] Complete remaining combinatorial algebra features (Grothendieck-style families, rank-aware relation discovery).
- [x] Publish a full reference-quality API guide and theorem-index.
