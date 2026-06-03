"""spdaot.config

Overview:
    This module contains configuration settings for the spdaot package.
"""
from __future__ import annotations

import copy
from contextlib import contextmanager

variables = {}
"""dict: keys are strings (variables names), values are Variable objects

Never use a variable name ending in the character 'i', since it is used to
denote inverses.
"""

relations = {}
"""dict: keys are of type VariableWord (left-hand side), values are of type
Relation (the whole relation)
"""

print_options = {'addsep': ' + ', 'mulsep': ' ', 'use_exponents': True}
"""dict

Keys are names of settings related to printing, values are the corresponding
settings.

Settings:
    addsep (string): inserted added variables when printing
    mulsep (string): inserted multiplied variables when printing
    use_exponents (bool): if True, a * a * a will display as a^3, and so forth
"""

# Internal rewrite-safety defaults. They can be tuned at runtime via assignment.
rewrite_max_steps = 10000
"""int: hard limit on rewrite applications in a single _simplify call."""


def _snapshot():
    """Return a deep snapshot of mutable configuration state."""
    return {
        'variables': copy.deepcopy(variables),
        'relations': copy.deepcopy(relations),
        'print_options': dict(print_options),
        'rewrite_max_steps': rewrite_max_steps,
    }


def reset():
    """Reset mutable global state for a clean test/session start."""
    variables.clear()
    relations.clear()
    print_options['addsep'] = ' + '
    print_options['mulsep'] = ' '
    print_options['use_exponents'] = True
    global rewrite_max_steps
    rewrite_max_steps = 10000


@contextmanager
def isolated():
    """
    Run code with temporary configuration state.

    This context manager snapshots the active state and restores it on exit,
    even if the enclosed block raises. It is useful for algebraic search and
    tests that need to create temporary variables or relations.
    """
    snapshot = _snapshot()
    try:
        yield
    finally:
        variables.clear()
        variables.update(snapshot['variables'])
        relations.clear()
        relations.update(snapshot['relations'])
        print_options.clear()
        print_options.update(snapshot['print_options'])
        global rewrite_max_steps
        rewrite_max_steps = snapshot['rewrite_max_steps']
