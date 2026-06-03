from __future__ import annotations

import spdaot
from spdaot import Variable
from spdaot.element import Element
from spdaot.odd import braided_differential


def test_braided_differential_unknown_symbol_does_not_mutate_globals():
    spdaot.config.reset()
    Variable('x')
    _ = braided_differential(Variable('x'), {'x': Element(1)}, lambda e: Element(0))
    assert 'y' not in spdaot.config.variables

    _ = braided_differential('y', {'x': Element(1)}, lambda e: Element(0))
    assert 'y' not in spdaot.config.variables
