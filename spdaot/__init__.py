"""spdaot."""

from .op import Op
from .element import (
    Element,
    make_grothendieck_family,
    make_poly_family,
    add_central_variable,
)
from .tools import relation_finder, relation_finder_ranked
from .variable import Variable, VariableWord
from .relation import Relation
from .odd import permutation_to_adjacent_transpositions, sn_action
from .config import reset, isolated
from .correctness import (
    assert_audit,
    check_elements,
    check_braided_leibniz,
    check_degree_signature_stable,
    check_differential_nilpotent,
    check_local_confluence,
    check_normal_form_idempotent,
    check_relation_consistency,
    check_relation_system,
    check_degree_homogeneous,
    run_audit,
)

__all__ = [
    'Op',
    'Element',
    'Variable',
    'VariableWord',
    'make_grothendieck_family',
    'Relation',
    'permutation_to_adjacent_transpositions',
    'sn_action',
    'make_poly_family',
    'add_central_variable',
    'relation_finder',
    'relation_finder_ranked',
    'reset',
    'isolated',
    'assert_audit',
    'check_braided_leibniz',
    'check_elements',
    'check_degree_signature_stable',
    'check_differential_nilpotent',
    'check_local_confluence',
    'check_normal_form_idempotent',
    'check_relation_consistency',
    'check_relation_system',
    'check_degree_homogeneous',
    'run_audit',
]
