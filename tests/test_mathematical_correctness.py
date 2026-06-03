from __future__ import annotations

import itertools
import random

import pytest

from spdaot import (
    Variable,
    VariableWord,
    Element,
    Relation,
    assert_audit,
    check_braided_leibniz,
    check_differential_nilpotent,
    check_local_confluence,
    check_relation_system,
    run_audit,
    make_poly_family,
)
from spdaot.odd import minus_Dn_braided_differentials, minus_s, braided_differential


def _var(name):
    return Variable(name, deg=1)


def test_invariant_contract_checklist_for_homogeneous_terms():
    _var('x')
    _var('y')
    Relation(VariableWord('y', 'x'), (1, VariableWord('x', 'y')))

    x = Element('x')
    y = Element('y')
    expr = (x + y) * x + Element(1)

    results = assert_audit(
        [expr],
        relations=True,
        require_homogeneous=False,
        require_signature_stable=True,
        check_confluence=True,
    )
    assert all(result.passed for result in results)
    assert any(result.name == 'local_confluence' for result in results)


def test_local_confluence_detects_divergence():
    Variable('x')
    Variable('y')

    Relation(VariableWord('x', 'y'), (1, VariableWord('x')))
    Relation(VariableWord('y', 'x'), (1, VariableWord('y')))

    result = check_local_confluence()
    assert result.passed is False
    assert 'non-confluent' in result.details.lower()


def test_differential_nilpotent_for_braided_differential_generators():
    x1 = _var('x1')
    x2 = _var('x2')
    x3 = _var('x3')

    d_ops = minus_Dn_braided_differentials(3, varletter='x')
    d1_plus = d_ops[0]

    samples = [
        Element(1),
        Element(x1),
        Element(x2),
        Element(x3),
        Element(x1) * Element(x2),
        Element(x2) * Element(x3) + Element(x1),
    ]

    results = check_differential_nilpotent(d1_plus, samples, label='d1_plus')
    assert all(result.passed for result in results)


def test_braided_leibniz_rule_for_odd_differentials():
    x1 = _var('x1')
    x2 = _var('x2')
    x3 = _var('x3')

    x_values = {'x1': Element(1), 'x2': Element(1), 'x3': Element(0)}
    braiding = lambda e: minus_s(e, 1, varletter='x')
    differential = lambda e: braided_differential(e, x_values, braiding)

    factors = [
        Element(1),
        Element(x1),
        Element(x2),
        Element(x3),
        Element(x1) * Element(x2),
        Element(x2) * Element(x3),
        Element(x1) * Element(x1),
        Element(x2) * Element(x2),
        Element(x3) * Element(x1),
    ]

    # include mixed products to mimic graded cases
    more = [
        a + b for a, b in itertools.combinations(factors[:4], 2)
    ]
    elements = factors + more

    results = check_braided_leibniz(
        differential,
        braiding,
        elements,
        label='d1_plus',
    )
    assert all(result.passed for result in results)


def test_isobaric_braided_differentials_use_x_i_multiplier():
    _var('x1')
    _var('x2')

    isobaric = minus_Dn_braided_differentials(3, varletter='x', isobaric=True)
    plain = minus_Dn_braided_differentials(3, varletter='x', isobaric=False)

    # For i=1 and i=2, the isobaric differential should be x_i * d_i^\pm.
    assert isobaric[0](Element('x1')) == Element('x1') * plain[0](Element('x1'))
    assert isobaric[2](Element('x1')) == -Element('x1') * plain[2](Element('x1'))
    assert isobaric[1](Element('x2')) == Element('x2') * plain[1](Element('x2'))
    assert isobaric[3](Element('x2')) == -Element('x2') * plain[3](Element('x2'))


def test_ground_truth_odd_commutation_family_from_arxiv_style_rules():
    x, y = make_poly_family('x', 'y', commute=-1)
    relation_checks = check_relation_system()
    assert all(result.passed for result in relation_checks)

    # ground-truth identity: yx = -xy (odd skew-commutation)
    assert Element(VariableWord('y', 'x')) + Element(VariableWord('x', 'y')) == Element(0)
    assert (x * y + y * x) == Element(0)


@pytest.mark.parametrize('size', [1, 2, 3, 4])
def test_relation_system_audit_on_sampled_polynomials(size):
    x = _var('x')
    y = _var('y')
    z = _var('z')

    Relation(VariableWord('z', 'x'), (1, VariableWord('x', 'z')))
    Relation(VariableWord('z', 'y'), (1, VariableWord('y', 'z')))

    words = [
        VariableWord(),
        VariableWord(x.name),
        VariableWord(y.name),
        VariableWord(z.name),
    ]
    current = words.copy()
    for _ in range(size):
        new = []
        for left, right in zip(words, current):
            new.extend([left * right, right * left])
        current.extend(new)

    elements = [Element(word) for word in current]
    elements.append(sum(elements[1:], Element(0)))

    results = assert_audit(
        elements,
        relations=True,
        require_homogeneous=False,
        require_signature_stable=True,
        check_confluence=True,
    )
    assert all(result.passed for result in results)


def test_audit_supports_bounded_sampling_and_pair_limits():
    x = _var('x')
    y = _var('y')
    z = _var('z')

    elements = [
        Element(1),
        Element(x),
        Element(y),
        Element(z),
        Element(x) + Element(y),
        Element(x) * Element(y),
    ]

    # exercise sample truncation: only first two elements should be checked
    bounded = run_audit(
        elements,
        relations=False,
        require_homogeneous=False,
        max_elements=2,
    )
    assert len([result for result in bounded if result.name == 'normal_form_idempotent']) == 2
    assert len([result for result in bounded if result.name.startswith('element_') and result.name.endswith('_normal_form')]) == 2

    # differential + Leibniz with bounded pair sampling
    zero_d = lambda _elt: Element(0)
    bounded_leibniz = run_audit(
        elements,
        relations=False,
        require_homogeneous=False,
        differential=zero_d,
        braiding=lambda _elt: Element(1),
        check_confluence=False,
        max_elements=3,
        max_leibniz_pairs=2,
    )
    assert all(result.passed for result in bounded_leibniz)
    assert len([result for result in bounded_leibniz if result.name.startswith('d_nilpotent_element_')]) == 3
    assert len([result for result in bounded_leibniz if result.name.startswith('d_leibniz_pair_')]) <= 2


def test_check_local_confluence_budgeted():
    x = _var('x')
    # one benign relation; budgeted run should be explicit and bounded
    Relation(x * x, (1, x))
    result = check_local_confluence(max_word_samples=0)
    assert result.passed is True


def test_randomized_word_sampling_stress_checks():
    random.seed(2026)
    x1 = _var('x1')
    x2 = _var('x2')
    x3 = _var('x3')
    x4 = _var('x4')
    vars = [x1, x2, x3, x4]

    # mild noncommutative relation system for a realistic stress surface
    Relation(VariableWord('x1', 'x2'), (1, VariableWord('x2', 'x1')))

    def random_word():
        length = random.randint(0, 4)
        if length == 0:
            return VariableWord()
        return VariableWord(*[random.choice(vars).name for _ in range(length)])

    elements = [Element(random_word()) for _ in range(64)]
    results = run_audit(
        elements,
        relations=True,
        require_homogeneous=True,
        check_confluence=True,
        max_elements=32,
        max_relation_checks=2,
        max_local_confluence_words=25,
        max_local_confluence_variants=8,
        max_leibniz_pairs=5,
    )
    assert all(result.passed for result in results)
