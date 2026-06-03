# Theorem and Identity Index

This file records the mathematical identities encoded and checked by
`spdaot.correctness` and covered by regression tests.

## Algebraic normalization

- **NF-idempotence:** `normalize(normalize(x)) = normalize(x)`
  - Implemented in `spdaot.correctness.check_normal_form_idempotent`.
  - Exercised in `tests/test_mathematical_correctness.py`.

- **Degree support stability:** Grading signature is preserved under reduction.
  - Implemented in `check_degree_signature_stable`.
  - Exercised in `tests/test_mathematical_correctness.py`.

## Rewrite/relations

- **Relation consistency:** `lhs` and `rhs` of every registered relation have equal
  normal form and compatible grading.
  - Implemented in `check_relation_consistency` and `check_relation_system`.
  - Exercised in `tests/test_correctness.py` and `tests/test_mathematical_correctness.py`.

- **Local confluence (critical-pair sanity):** one-step rewrites from critical
  source words normalize to equivalent outputs.
  - Implemented in `check_local_confluence`.
  - Exercised in `tests/test_mathematical_correctness.py`.

## Grothendieck-style families

- **Rank-aware weakly increasing family construction:** finite families built by
  word-length with Grothendieck-like duplicate multiplicities.
  - Implemented in `element.make_grothendieck_family`.
  - Exercised in `tests/test_core_types.py`.

## Odd differential structure

- **Nilpotence:** `d_i(d_i(x)) = 0`.
  - Implemented in `check_differential_nilpotent`.
  - Exercised in `tests/test_mathematical_correctness.py`.

- **Braided Leibniz rule:**
  `d(xy) = d(x) y + w(x)d(y)`.
  - Implemented in `check_braided_leibniz`.
  - Exercised in `tests/test_mathematical_correctness.py`.

## Symmetric-group action

- **Permutation to adjacent transposition word:** canonical bubble-sort decomposition
  in type A one-line notation.
  - Implemented in `spdaot.odd.permutation_to_adjacent_transpositions`.
  - Exercised via `sn_action` tests in `tests/test_operators_and_odd.py`.

- **Type-A operator synthesis:** `sn_action(permutation)` returns a composed `Op`.
  - Implemented in `spdaot.odd.sn_action`.

## References

See `SPECIFICATION.md` for the literature grounding and further identifiers.
