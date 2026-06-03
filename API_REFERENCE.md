# API Reference

This project exposes a small, explicit API for noncommutative polynomial-like
expressions with rewrite relations.

## Package exports (`spdaot`)

### Core algebra

`Variable`
- `Variable(name, deg=0, register=False, make_inverse=False)`
- Equality, hashing, and `*` for concatenation into `VariableWord`.

`VariableWord`
- Ordered word of registered variable names.
- Supports concatenation, normalization for printing, and transformation.

`Element`
- Linear combination of `VariableWord` terms.
- Supports `+`, `-`, `*`, `**`, and rewriting via implicit normalization.

`Relation`
- Register rewrite rule: `lhs = sum(coeff_i * rhs_i)`.
- Stored in `spdaot.config.relations` by `lhs`.

`Op`
- Function-like operator with composition (`*`) and addition (`+`) semantics.
- `identity` constant for the identity map.

## Construction helpers

`make_poly_family(*names, commute=1, inverses=False)`
- Registers the requested variables and canonical pairwise commutation relations.

`make_grothendieck_family(*variables, max_degree, beta=1)`
- Builds a finite family `(G_0, ..., G_max_degree)`.
- `G_k` is a weighted weakly increasing word sum with `beta`-power
  multiplicities.

`add_central_variable(name)`
- Registers a new central variable and relations commuting with existing variables.

`permutation_to_adjacent_transpositions(permutation)`
- Converts a one-line permutation into adjacent transpositions.

`sn_action(permutation, varletter='x', sign=1)`
- Builds an `Op` from adjacent-transposition generators (`sign=1` for `Bn_plus`,
  `sign=-1` for `-D_n` conventions).

## Search and analysis

`relation_finder(terms, ...)`
- Exhaustive linear relation search across a finite term family.

`relation_finder_ranked(terms, ..., rank=None, keep=None, ...)`
- Ranking-aware wrapper for `relation_finder` with pre-sort and optional truncation.

## Correctness and audit

### Element and relation checks
- `check_normal_form_idempotent`
- `check_degree_signature_stable`
- `check_degree_homogeneous`
- `check_relation_consistency`
- `check_relation_system(require_degree_match=True, max_relations=None)`
- `check_local_confluence(max_word_samples=None, max_variants=None)`
- `check_differential_nilpotent(differential, elements, max_elements=None)`
- `check_braided_leibniz(differential, braiding, elements, max_pairs=None)`

### Audit runners

`run_audit(...)` and `assert_audit(...)`
- Aggregate the checks above with guard rails:
  - `max_elements`
  - `max_relation_checks`
  - `max_local_confluence_words`
  - `max_local_confluence_variants`
  - `max_leibniz_pairs`
- `assert_audit` raises `RuntimeError` on first failing check.

## Correctness contracts

- Normal-form idempotence: `_simplify` then `_simplify` is stable.
- Degree support signature stability across simplification.
- Relation rewrite loop detection via explicit runtime error.
- Optional graded differential checks:
  - `d(d(x)) = 0`
  - braided Leibniz compatibility on sampled factors.
- One-step local-confluence on critical words where configured.

## Entry points

- See `README.md` for usage examples and project status.
- See `SPECIFICATION.md` and `THEOREM_INDEX.md` for mathematical grounding.
