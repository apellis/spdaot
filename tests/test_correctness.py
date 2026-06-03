from __future__ import annotations

import pytest

from spdaot import (
    Variable, Element, Relation, VariableWord,
    assert_audit, check_degree_homogeneous,
    check_normal_form_idempotent, check_relation_consistency,
)


def test_algebraic_invariants_no_relations():
    x = Variable('x')
    y = Variable('y')
    z = Variable('z')
    one = Element(1)
    zero = Element(0)

    ux = Element(x)
    uy = Element(y)
    uz = Element(z)

    assert ux + zero == ux
    assert zero + ux == ux
    assert ux * one == ux
    assert one * ux == ux
    assert (ux + uy) == (uy + ux)
    assert ((ux * uy) * uz) == (ux * (uy * uz))
    assert (ux * (uy + uz)) == (ux * uy + ux * uz)


def test_simplify_idempotent_and_loop_free():
    x, y = (Variable('x'), Variable('y'))
    Relation(VariableWord('y', 'x'), (1, VariableWord('x', 'y')))

    expr = Element(VariableWord('y', 'x'))
    simplified = expr.copy()
    simplified_again = simplified.copy()

    simplified_again._simplify()
    assert simplified_again == simplified
    assert simplified_again == simplified


def test_rewrite_loop_is_detected():
    x = Variable('x')
    lhs = VariableWord('x')
    # x -> x should create a non-terminating rewrite
    Relation(lhs, (1, lhs))
    with pytest.raises(RuntimeError):
        Element(lhs)


def test_correctness_audit_checks_idempotence_and_homogeneity():
    x, y = (Variable('x'), Variable('y'))
    Relation(VariableWord('y', 'x'), (1, VariableWord('x', 'y')))

    expr = (Element(x) + Element(y)) * Element(x)
    assert check_normal_form_idempotent(expr).passed is True
    assert check_degree_homogeneous(expr).passed is True
    assert any(r.passed for r in assert_audit([expr]) if r.name == 'normal_form_idempotent')


def test_relation_consistency_reports_non_terminating():
    x = Variable('x')
    bad_relation = Relation(VariableWord('x'), (1, VariableWord('x')))
    result = check_relation_consistency(bad_relation)
    assert result.passed is False
    assert 'terminate' in result.details.lower()
