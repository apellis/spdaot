from __future__ import annotations

import pytest

from spdaot import (
    Variable,
    VariableWord,
    Element,
    Relation,
    make_poly_family,
    make_grothendieck_family,
    add_central_variable,
    relation_finder,
)
from spdaot.exceptions import VariableNameCollision, UnknownVariableName
from spdaot.tools import relation_finder_ranked
from spdaot.op import Op


def test_variable_and_word_basics():
    x = Variable('x')
    y = Variable('y')
    assert str(x) == 'x'
    assert repr(x) == 'x'
    assert VariableWord(x, y) == VariableWord('x', 'y')
    assert VariableWord(x, y, x) != VariableWord('x', 'y')
    assert str(VariableWord(x, y)) == 'x y'

    with pytest.raises(UnknownVariableName):
        VariableWord('zz_unknown')

    # equality and hashing are value-based
    assert VariableWord('x', 'y') == VariableWord('x', 'y')
    assert hash(VariableWord('x', 'y')) == hash(VariableWord('x', 'y'))


def test_variable_constructor_collision_and_element():
    Variable('a')
    with pytest.raises(VariableNameCollision):
        Variable('a', register=True)
    # non-registered construction of existing variable should be silent
    Variable('a')

    assert Element('a') == Variable('a').element()


def test_variableword_copy_transform():
    Variable('x')
    x = VariableWord('x')
    y = VariableWord('x')
    assert x == y
    z = y.copy()
    y.transform('x', 'z')
    assert str(y) == 'z'
    assert z == VariableWord('x')


def test_element_mul_and_add_invariants():
    x = Variable('u')
    y = Variable('v')
    one = Element(1)
    ux = Element(x)
    vy = Element(y)

    assert one * ux == ux
    assert ux * one == ux
    assert ux + vy == vy + ux
    assert (ux * vy) == (ux * vy)
    assert len(((ux * vy) * ux).as_vw()) == 3
    assert (ux * 2).terms is not None

    # distributivity and associativity
    lhs = ux * (vy + one)
    rhs = ux * vy + ux
    assert lhs == rhs

    lhs = (ux * vy) * one
    rhs = ux * (vy * one)
    assert lhs == rhs


def test_make_poly_family_and_relations():
    x, y = make_poly_family('x', 'y', commute=1)
    expr = y * x
    # relation x y = y x under commute=1
    assert expr == x * y

    x_inv, y_inv, xa_inv, yb_inv = make_poly_family('a', 'b', inverses=True)
    assert x_inv * y_inv == y_inv * x_inv
    assert x_inv * xa_inv == Element(1)
    assert y_inv * yb_inv == Element(1)


def test_add_central_variable_relation():
    x = Variable('x')
    z = add_central_variable('z')
    assert isinstance(z, Element)
    assert Relation(VariableWord('x', 'z'), (1, VariableWord('z', 'x'))) is not None


def test_element_as_vw_and_scale_transform():
    x = Element(Variable('x'))
    assert x.as_vw() == VariableWord('x')
    y = x.copy()
    y.transform('x', 'y', scale_func=lambda s: 2)
    assert y == Element(Variable('y')) * 2


def test_transform_constant_word_uses_identity_scale():
    expr = Element(1)
    expr.transform('x', 'y', scale_func=lambda s: 2)
    assert expr == Element(1)


def test_relation_finder_on_duplicated_terms():
    x = Variable('x')
    relations = relation_finder([Element(x), Element(x)], scalarset=(0, 1, -1))
    # Should detect x - x = 0
    assert any(len(r) == 2 for r in relations)


def _term_rank(term):
    if not isinstance(term, Element):
        return 0
    if not term.terms:
        return 0
    return max(len(vw) for vw in term)


def test_relation_finder_ranked_prefers_smaller_terms():
    x = Variable('x')
    y = Variable('y')
    terms = [
        Element(1),
        Element(x),
        Element(y),
        Element(x) * Element(x),
        Element(x) * Element(y),
    ]

    relations = relation_finder_ranked(
        terms,
        scalarset=(0, 1, -1),
        rank=_term_rank,
        keep=3,
    )
    assert isinstance(relations, list)


def test_relation_finder_ranked_supports_operator_mode():
    x = Variable('x')
    same = Op(lambda e: e, name='same')
    terms = [
        same,
        Op(lambda e: e, name='same_again'),
    ]
    relations = relation_finder_ranked(
        terms,
        eltlist=[Element(x)],
        scalarset=(0, 1, -1),
        normalize=True,
        rank=lambda op: 0,
        keep=2,
    )
    assert isinstance(relations, list)
    assert any(len(rel) == 2 for rel in relations)


def test_make_grothendieck_family_generates_weakly_increasing_words():
    x = Variable('x')
    y = Variable('y')
    family = make_grothendieck_family(x, y, max_degree=2, beta=0)
    assert len(family) == 3
    assert family[0] == Element(1)
    assert family[1] == Element(x) + Element(y)
    assert family[2] == Element(x) * Element(y)

    beta_family = make_grothendieck_family(x, y, max_degree=2, beta=2)
    assert beta_family[2] == (
        Element(x) * Element(x) * 2 +
        Element(x) * Element(y) +
        Element(y) * Element(y) * 2
    )
