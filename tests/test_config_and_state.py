from __future__ import annotations

from spdaot import Variable, VariableWord, Relation, reset, isolated
import spdaot


def test_config_isolated_context_restores_state():
    reset()
    Variable('x')
    Relation(VariableWord('x'), (1, VariableWord('x', 'x')))
    baseline_variables = set(spdaot.config.variables)
    baseline_relations = set(spdaot.config.relations)

    with isolated():
        Variable('y')
        Relation(VariableWord('x', 'x'), (1, VariableWord('x', 'x', 'x')))
        assert 'y' in spdaot.config.variables
        assert VariableWord('x', 'x') in spdaot.config.relations

    assert set(spdaot.config.variables) == baseline_variables
    assert set(spdaot.config.relations) == baseline_relations


def test_isolated_restores_print_and_rewrite_limits():
    from spdaot import config
    reset()
    default_steps = config.rewrite_max_steps

    with isolated():
        config.rewrite_max_steps = 3
        config.print_options['mulsep'] = '|'

    assert config.rewrite_max_steps == default_steps
    assert config.print_options['mulsep'] == ' '
    assert config.print_options['addsep'] == ' + '
    assert config.print_options['use_exponents'] is True


def test_reset_restores_rewrite_max_steps_to_default():
    from spdaot import config
    reset()
    baseline = config.rewrite_max_steps
    config.rewrite_max_steps = baseline + 17
    reset()

    assert config.rewrite_max_steps == baseline
