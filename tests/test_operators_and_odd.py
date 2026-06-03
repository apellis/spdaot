from __future__ import annotations

import pytest

from spdaot import Variable, Element
from spdaot.op import Op
from spdaot.odd import (
    minus_Dn_generators,
    Bn_plus_generators,
    minus_Dn_braided_differentials,
    minus_Dn_hecke_generators,
    braided_differential,
    permutation_to_adjacent_transpositions,
    sn_action,
)


def test_operator_composition_and_addition():
    f = Op(lambda x: x + 1, name='f')
    g = Op(lambda x: x * 2, name='g')
    h = f + g
    assert h(3) == 10

    k = f * g
    assert k(3) == (3 * 2) + 1
    # right-multiplication by scalar
    assert (2 * f)(4) == 10
    # left-multiplication by scalar
    assert (f * 2)(4) == 10


def test_operator_invalid_input():
    with pytest.raises(TypeError):
        Op(3)


def test_minus_bn_generators_shapes():
    gens = minus_Dn_generators(4)
    assert len(gens) == 6
    assert all(isinstance(g, Op) for g in gens)
    assert str(gens[0]).startswith('-s_')

    sig = Bn_plus_generators(3)
    assert len(sig) == 4
    assert all(isinstance(g, Op) for g in sig)


def test_braided_differentials_act_on_scalar_and_zero():
    dx = braided_differential(Variable('x'), {'x': Element(1)}, lambda e: Element(0))
    assert dx == Element(1)

    dz = braided_differential(1, {'x': Element(1)}, lambda e: Element(0))
    assert dz == Element(0)


def test_differential_generators_return_ops():
    n = 3
    ds = minus_Dn_braided_differentials(n)
    hs = minus_Dn_hecke_generators(n, qletter='q')
    assert len(ds) == 2 * (n - 1)
    assert len(hs) == 2 * (n - 1)
    assert all(isinstance(d, Op) for d in ds)
    assert all(isinstance(h, Op) for h in hs)


def test_sn_action_from_permutation_word():
    assert permutation_to_adjacent_transpositions([1, 2, 3, 4]) == []
    assert permutation_to_adjacent_transpositions([2, 1, 3]) == [1]

    identity_action = sn_action([1, 2, 3], varletter='x')
    op = sn_action([2, 1, 3], varletter='x', sign=1)

    x = Element(Variable('x1'))
    assert identity_action(Element(1) + x) == Element(1) + x
    assert op(Element(Variable('x1'))) == Element(Variable('x2'))
