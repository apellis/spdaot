# Specification

## Overview

`spdaot` implements a small noncommutative symbolic algebra engine with explicit rewrite systems.

### Module map

- `variable`: `Variable`, `VariableWord`, and degree metadata.
- `element`: `Element` and polynomial-family helpers (`make_poly_family`, `make_grothendieck_family`, `add_central_variable`).
- `relation`: `Relation` registration and rendering.
- `op`: `Op` composition/action abstraction.
- `tools`: `relation_finder` and `relation_finder_ranked` utilities for finite-set search.
- `odd`: odd Schubert/Hecke-style operator generators and braided differentials.
- `correctness`: deterministic audit checks for rewrite correctness and relation consistency.
- `config`: mutable global state and isolated execution contexts.
- `frosting`: core functional helpers (`compose`, `memo`, …).
- `exceptions`: custom exception types.
- `tests`: historical placeholder module retained for compatibility.

### Module dependencies

- `variable`: `config`, `exceptions`, `frosting`
- `relation`: `config`, `variable`
- `element`: `config`, `variable`, `relation`
- `op`: `frosting`
- `tools`: `element`, `op`
- `odd`: `variable`, `element`, `op`
- `correctness`: `element`, `relation`
- `tests`: all modules

## User-facing components

### Classes

- `Variable`, `VariableWord` (`variable`)
- `Element`, `make_poly_family`, `make_grothendieck_family`, `add_central_variable` (`element`)
- `Relation` (`relation`)
- `Op` (`op`)
- `CheckResult`, `run_audit`, `assert_audit`, and check helpers (`correctness`)

### Functions

- `relation_finder`, `relation_finder_ranked` (`tools`)
- `config.reset`, `config.isolated` (`config`)
- `check_normal_form_idempotent`, `check_relation_consistency`,
  `check_degree_signature_stable`, `check_relation_system`,
  `check_local_confluence`, `check_differential_nilpotent`,
  `check_braided_leibniz`, and related helpers (`correctness`)
  (`correctness`)

## Correctness roadmap (phased)

### Phase 1 — Foundations

Goal: make algebraic operations robust and non-accidental.

- deterministic term handling for constants and scalars
- explicit variable/word lifecycle checks
- `config.isolated()` for scoped global-state experiments
- no accidental global mutation from differential evaluation on unknown symbols

### Phase 2 — Auditable mathematics

Goal: expose mathematically grounded validation hooks that can be run in CI and locally.

- idempotence checks for normalization
- relation consistency checks including non-termination detection
- degree support consistency checks for graded expressions
- batch audit entry points for elements and full registered relation systems
- one-step local confluence checks on critical source words
- odd differential identities (`d_i^2 = 0`, graded Leibniz)
- sampled exhaustive checks against odd commutation families
- randomized bounded sampling stress checks for rewrite stability and graded identities

### Phase 3 — Delivery/tooling

Goal: modern Python packaging and reproducible verification.

- project metadata in `pyproject.toml`
- exported correctness API in package root
- expanded regression suite for core and correctness behavior
- explicit documentation of mathematical context, API reference, and theorem index

## Mathematical grounding

The implementation is aligned to the odd/nilHecke and categorification literature for
motivation and invariants:

1. A. P. Ellis, M. Khovanov, A. Lauda, *The odd nilHecke algebra and its diagrammatics*  
   arXiv: [1111.1320](https://arxiv.org/abs/1111.1320)
2. A. P. Ellis, Y. Qi, *The differential graded odd nilHecke algebra*  
   arXiv: [1504.01712](https://arxiv.org/abs/1504.01712)
3. M. Khovanov, A. D. Lauda, *A diagrammatic approach to categorification of quantum groups I*  
   arXiv: [0803.4121](https://arxiv.org/abs/0803.4121)
4. J. Brundan, A. Kleshchev, *Blocks of cyclotomic Hecke algebras and Khovanov-Lauda algebras*  
   arXiv: [0808.2032](https://arxiv.org/abs/0808.2032)
5. R. Ragavender, *Odd Dunkl Operators and nilHecke Algebras*  
   arXiv: [1707.04667](https://arxiv.org/abs/1707.04667)
6. I. Johnson, W. Wang, *Spin nilHecke algebras of classical type*  
   arXiv: [1706.06240](https://arxiv.org/abs/1706.06240)

## Tests

See `tests/` for:

- core algebra laws,
- operator and odd-action behavior,
- relation-finder search behavior,
- isolation/rollback of package state,
- mathematical audit checks.

## Examples

`tests` and the public API are intended to be the primary executable examples.

See [`THEOREM_INDEX.md`](./THEOREM_INDEX.md) for a concrete checklist of
verified identities and the tests that exercise them.
