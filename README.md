# Module: `spdaot`
#### Alexander Ellis, 2016

This module replaces the following deprecated modules:

* `symmetric`
* `manin_schechtman`
* `nc_polynomial`
* `mystic`
* `odd_code`
* `zero_hecke`

I’ve modernized this codebase so the core symbolic engine runs as a Python package on
modern tooling with explicit mathematical validation hooks.

## Roadmap

### Phase 1 — Core algebra and correctness hardening
- Python 3 modern API cleanup and stronger type safety in rewrites
- Deterministic global-state control (`config.isolated()` + `config.reset()`)
- Side-effect hardening in differential utilities

### Phase 2 — Verification layer
- New `spdaot.correctness` module:
  - normal-form idempotence checks
  - term degree signature checks
  - relation consistency checks (including non-terminating rewrite loops)
  - batch audit helpers (`run_audit`, `assert_audit`)
- Expanded regression coverage covering failures and invariants

### Phase 3 — Packaging and documentation
- Public API export of correctness primitives
- Modernized project metadata in `pyproject.toml`
- Updated roadmap/specification docs with mathematical grounding references

See SPECIFICATION.md for documentation.
See THEOREM_INDEX.md for validated identities and test mappings.


## Completed capabilities

- Variable and variable-word algebra (`Variable`, `VariableWord`)
- Rewriting relations and simplification (`Relation`, `Element`, automatic normalization)
- Group-like actions and operators (`Op`, `Bn_plus_generators`, braided differential tools)
- Scalar relation search (`relation_finder`)

## Remaining roadmap (from historical project notes)

- S_n action on `S_1(V)` (implemented)
- Rank-aware relation finder (`relation_finder_ranked`)
- Grothendieck-style weakly increasing families (`make_grothendieck_family`)
- explicit high-branch combinatorial constructions (`run_audit` stress sampling, seedable checks)

##### Contact

Open a PR or issue

### API references

- `API_REFERENCE.md`
- `THEOREM_INDEX.md`
- `SPECIFICATION.md`

### Local verification

```bash
bash scripts/run_audit.sh
```

This runs the mathematical audit-focused tests and mirrors the CI audit job.
