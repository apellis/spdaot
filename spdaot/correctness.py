"""spdaot.correctness

Deterministic mathematical validation utilities for algebraic expressions.
"""

from __future__ import annotations

from collections import defaultdict
from dataclasses import dataclass
from typing import Iterable, List, Optional, Sequence

from . import config
from .element import Element
from .relation import Relation
from .variable import VariableWord


@dataclass(frozen=True)
class CheckResult:
    """Result of a mathematical check."""

    name: str
    passed: bool
    details: str = ''


def _to_element(value) -> Element:
    if isinstance(value, Element):
        return value
    return Element(value)


def _normalize(element: Element) -> Element:
    normalized = element.copy()
    normalized._simplify()
    return normalized


def _degree_signature(elt: Element):
    """Return total coefficient per monomial degree."""
    value = _to_element(elt).copy()
    value._simplify()
    out = {}
    for varword, coeff in value.terms.items():
        if coeff == 0:
            continue
        degree = varword.degree()
        out[degree] = out.get(degree, 0) + coeff
    return tuple(sorted(out.items()))


def check_normal_form_idempotent(expression) -> CheckResult:
    """Check that repeated normalization does not change an element."""
    element = _to_element(expression)
    try:
        first = element.copy()
        first._simplify()
        second = first.copy()
        second._simplify()
    except Exception as exc:
        return CheckResult(
            'normal_form_idempotent',
            False,
            f'normalization raised {exc.__class__.__name__}: {exc}',
        )
    return CheckResult(
        'normal_form_idempotent',
        first == second,
        'idempotent check passed',
    )


def check_degree_signature_stable(expression) -> CheckResult:
    """Check that degree support is preserved by normalization."""
    element = _to_element(expression)
    try:
        before = _degree_signature(element)
        after = _degree_signature(_normalize(element))
    except Exception as exc:
        return CheckResult(
            'degree_signature_stable',
            False,
            f'degree check failed: {exc.__class__.__name__}: {exc}',
        )
    return CheckResult(
        'degree_signature_stable',
        before == after,
        f'degree signature before={before!r}, after={after!r}',
    )


def check_degree_homogeneous(expression) -> CheckResult:
    """Check that every surviving monomial has the same total degree."""
    signature = _degree_signature(_to_element(expression))
    return CheckResult(
        'degree_homogeneous',
        len(signature) <= 1,
        f'degree signature: {signature!r}',
    )


def check_relation_consistency(
    relation: Relation,
    *,
    require_degree_match: bool = True,
) -> CheckResult:
    """Check that a relation is stable under simplification and compatible with grading."""
    try:
        lhs = _to_element(relation.lhs)
        rhs = Element({vw: coeff for coeff, vw in relation.rhs})
        lhs_simplified = _normalize(lhs)
        rhs_simplified = _normalize(rhs)
    except RuntimeError as exc:
        return CheckResult(
            f'relation_{relation.lhs}',
            False,
            f'rewrite did not terminate: {exc}',
        )
    except Exception as exc:
        return CheckResult(
            f'relation_{relation.lhs}',
            False,
            f'failed while checking relation: {exc.__class__.__name__}: {exc}',
        )

    if lhs_simplified != rhs_simplified:
        return CheckResult(
            f'relation_{relation.lhs}',
            False,
            'lhs and rhs do not reduce to the same normal form',
        )

    if require_degree_match and _degree_signature(lhs) != _degree_signature(rhs):
        return CheckResult(
            f'relation_{relation.lhs}',
            False,
            f'degree mismatch lhs={_degree_signature(lhs)!r}, rhs={_degree_signature(rhs)!r}',
        )

    return CheckResult(
        f'relation_{relation.lhs}',
        True,
        'consistent with right-hand side',
    )


def check_relation_system(
    *,
    require_degree_match: bool = True,
    max_relations: Optional[int] = None,
) -> List[CheckResult]:
    """Run consistency checks for all currently registered relations."""
    relations = list(config.relations.values())
    if max_relations is not None:
        if not isinstance(max_relations, int) or max_relations < 0:
            raise ValueError('max_relations must be a non-negative integer')
        relations = relations[:max_relations]

    return [
        check_relation_consistency(relation, require_degree_match=require_degree_match)
        for relation in relations
    ]


def _apply_single_rewrite(vw, coeff, relation):
    """Yield terms produced by rewriting one rule on a single monomial."""
    lhs = relation.lhs
    if not relation.rhs:
        return
    lhs_parts = lhs._tuplify()
    if not lhs_parts:
        return
    vw_parts = vw._tuplify()
    lhs_len = len(lhs_parts)
    if len(vw_parts) < lhs_len:
        return

    for start in range(len(vw_parts) - lhs_len + 1):
        if tuple(vw_parts[start:start + lhs_len]) != lhs_parts:
            continue

        before_vw = VariableWord(*vw_parts[:start])
        after_vw = VariableWord(*vw_parts[start + lhs_len:])
        for rhs_coeff, rhs_vw in relation.rhs:
            yield before_vw * rhs_vw * after_vw, coeff * rhs_coeff


def _one_step_rewrite_variants(element: Element) -> List[Element]:
    """Compute distinct one-step rewrite outcomes (without recursive simplification)."""
    if not isinstance(element, Element):
        element = _to_element(element)
    variants = []
    if not config.relations:
        return variants

    all_relations = list(config.relations.values())
    for term_vw, term_coeff in element.terms.items():
        if term_coeff == 0:
            continue
        base_terms = {
            other_vw: other_coeff
            for other_vw, other_coeff in element.terms.items()
            if other_vw != term_vw and other_coeff != 0
        }
        for relation in all_relations:
            candidates = []
            for replacement_vw, replacement_coeff in _apply_single_rewrite(
                term_vw,
                term_coeff,
                relation,
            ):
                candidate_terms = defaultdict(element._coeff_initializer, dict(base_terms))
                candidate_terms[replacement_vw] += replacement_coeff
                expr = Element(0, coeff_initializer=element._coeff_initializer)
                expr.terms = defaultdict(element._coeff_initializer, {
                    vw: value
                    for vw, value in candidate_terms.items()
                    if value != 0
                })
                candidates.append(expr)
            variants.extend(candidates)

    return variants


def _raw_element_from_word(vw, coeff_initializer=int):
    """Create an Element from a single word without automatic simplification."""
    element = Element(0, coeff_initializer=coeff_initializer)
    element.terms = defaultdict(coeff_initializer, {vw: 1})
    return element


def _normalize_signature(expr: Element):
    normalized = _normalize(expr)
    return normalized._terms_signature()


def _coerce_elements(elements: Optional[Iterable], *, max_elements: Optional[int] = None):
    materialized = [] if elements is None else list(elements)
    if max_elements is not None:
        if not isinstance(max_elements, int) or max_elements < 0:
            raise ValueError('max_elements must be a non-negative integer')
        materialized = materialized[:max_elements]
    return materialized


def check_local_confluence(
    *,
    max_word_samples: Optional[int] = None,
    max_variants: Optional[int] = None,
) -> CheckResult:
    """Check one-step local confluence on critical pair test words."""
    relations = list(config.relations.values())
    if not relations:
        return CheckResult('local_confluence', True, 'no relations configured')

    # Critical-word candidates: each lhs, pairwise concatenations, and
    # left/right context extensions to force overlapping matches.
    symbols = sorted({symbol for relation in relations for symbol in relation.lhs._tuplify()})
    candidate_words = {
        rel.lhs
        for rel in relations
    }
    for left in relations:
        for right in relations:
            candidate_words.add(left.lhs * right.lhs)
            for symbol in symbols:
                candidate_words.add(left.lhs * VariableWord(symbol))
                candidate_words.add(VariableWord(symbol) * left.lhs)

    candidate_list = sorted(candidate_words, key=lambda w: w._tuplify())
    if max_word_samples is not None:
        if not isinstance(max_word_samples, int) or max_word_samples < 0:
            raise ValueError('max_word_samples must be a non-negative integer')
        candidate_list = candidate_list[:max_word_samples]

    for vw in candidate_list:
        from_source = _raw_element_from_word(vw)
        variants = _one_step_rewrite_variants(from_source)
        if len(variants) < 2:
            continue

        if max_variants is not None:
            if not isinstance(max_variants, int) or max_variants < 2:
                raise ValueError('max_variants must be an integer >= 2')
            variants = variants[:max_variants]
        signatures = {
            _normalize_signature(variant)
            for variant in variants
        }
        if len(signatures) > 1:
            normalized = [
                str(_normalize(v)) for v in variants
            ]
            return CheckResult(
                'local_confluence',
                False,
                f'non-confluent one-step rewrites on {vw}: {normalized}',
            )

    return CheckResult('local_confluence', True, 'local critical-pair rewrites agree')


def check_elements(
    elements: Sequence,
    *,
    require_homogeneous: bool = True,
    require_signature_stable: bool = True,
    max_elements: Optional[int] = None,
) -> List[CheckResult]:
    """Run core consistency checks on a sequence of elements."""
    elements = _coerce_elements(elements, max_elements=max_elements)
    results: List[CheckResult] = []
    for idx, element in enumerate(elements, start=1):
        results.append(check_normal_form_idempotent(element))
        if require_signature_stable:
            results.append(check_degree_signature_stable(element))
        if require_homogeneous:
            results.append(check_degree_homogeneous(element))
        else:
            results.append(CheckResult(
                f'element_{idx}_normal_form',
                True,
                'homogeneity check disabled',
            ))
    return results


def check_differential_nilpotent(
    differential,
    elements: Iterable,
    *,
    label: str = 'd',
    max_elements: Optional[int] = None,
) -> List[CheckResult]:
    """Check d^2 = 0 on a collection of elements."""
    elements = _coerce_elements(elements, max_elements=max_elements)
    results: List[CheckResult] = []
    for idx, element in enumerate(elements, start=1):
        expr = _to_element(element)
        try:
            once = differential(expr)
            twice = differential(once)
        except Exception as exc:
            results.append(CheckResult(
                f'{label}_nilpotent_element_{idx}',
                False,
                f'exception while evaluating differential: {exc.__class__.__name__}: {exc}',
            ))
            continue

        results.append(CheckResult(
            f'{label}_nilpotent_element_{idx}',
            twice == Element(0),
            f'first application={once!r}, second={twice!r}',
        ))
    return results


def check_braided_leibniz(
    differential,
    braiding,
    elements: Sequence,
    *,
    label: str = 'd',
    max_pairs: Optional[int] = None,
) -> List[CheckResult]:
    """Check the braided Leibniz rule on sampled factor pairs."""
    results: List[CheckResult] = []
    if len(elements) < 2:
        return [
            CheckResult(
                f'{label}_leibniz',
                True,
                'not enough samples to check Leibniz',
            )
        ]

    pair_count = 0
    for i, left in enumerate(elements):
        for right in elements[i:]:
            if max_pairs is not None and pair_count >= max_pairs:
                return results
            pair_count += 1
            l = _to_element(left)
            r = _to_element(right)
            try:
                lhs = differential(l * r)
                rhs = differential(l) * r + braiding(l) * differential(r)
            except Exception as exc:
                results.append(CheckResult(
                    f'{label}_leibniz_pair_{pair_count}',
                    False,
                    f'exception while checking pair {l}⊗{r}: {exc.__class__.__name__}: {exc}',
                ))
                continue

            results.append(CheckResult(
                f'{label}_leibniz_pair_{pair_count}',
                lhs == rhs,
                f'left={lhs!r}, right={rhs!r}',
            ))
    return results


def run_audit(
    elements: Optional[Iterable] = None,
    *,
    relations: bool = True,
    require_homogeneous: bool = True,
    require_signature_stable: bool = True,
    differential=None,
    braiding=None,
    leibniz_elements: Optional[Sequence] = None,
    check_confluence: bool = True,
    require_relation_degree_match: bool = True,
    max_elements: Optional[int] = None,
    max_relation_checks: Optional[int] = None,
    max_local_confluence_words: Optional[int] = None,
    max_local_confluence_variants: Optional[int] = None,
    max_leibniz_pairs: Optional[int] = None,
) -> List[CheckResult]:
    """Run the configured mathematical checks and return all check results."""
    if elements is None:
        elements = []
    sample_elements = _coerce_elements(elements, max_elements=max_elements)

    if max_relation_checks is not None:
        if not isinstance(max_relation_checks, int) or max_relation_checks < 0:
            raise ValueError('max_relation_checks must be a non-negative integer')

    results: List[CheckResult] = []
    results.extend(
        check_elements(
            sample_elements,
            require_homogeneous=require_homogeneous,
            require_signature_stable=require_signature_stable,
            max_elements=None,
        )
    )

    if relations:
        results.extend(
            check_relation_system(
                require_degree_match=require_relation_degree_match,
                max_relations=max_relation_checks,
            )
        )
        if check_confluence:
            results.append(
                check_local_confluence(
                    max_word_samples=max_local_confluence_words,
                    max_variants=max_local_confluence_variants,
                )
            )

    if differential is not None:
        target_elements = sample_elements
        results.extend(
            check_differential_nilpotent(
                differential,
                target_elements,
                max_elements=max_elements,
            )
        )
        if braiding is not None:
            sample = list(leibniz_elements or target_elements)
            sample = _coerce_elements(sample, max_elements=max_elements)
            if sample:
                results.extend(
                    check_braided_leibniz(
                        differential,
                        braiding,
                        sample,
                        label='d',
                        max_pairs=max_leibniz_pairs,
                    )
                )

    return results


def assert_audit(elements: Optional[Iterable] = None, *,
                relations: bool = True,
                require_homogeneous: bool = True,
                require_signature_stable: bool = True,
                differential=None,
                braiding=None,
                leibniz_elements: Optional[Sequence] = None,
                check_confluence: bool = True,
                require_relation_degree_match: bool = True,
                max_elements: Optional[int] = None,
                max_relation_checks: Optional[int] = None,
                max_local_confluence_words: Optional[int] = None,
                max_local_confluence_variants: Optional[int] = None,
                max_leibniz_pairs: Optional[int] = None,
                ) -> List[CheckResult]:
    """Run the checks and raise if any check fails."""
    results = run_audit(
        elements,
        relations=relations,
        require_homogeneous=require_homogeneous,
        require_signature_stable=require_signature_stable,
        differential=differential,
        braiding=braiding,
        leibniz_elements=leibniz_elements,
        check_confluence=check_confluence,
        require_relation_degree_match=require_relation_degree_match,
        max_elements=max_elements,
        max_relation_checks=max_relation_checks,
        max_local_confluence_words=max_local_confluence_words,
        max_local_confluence_variants=max_local_confluence_variants,
        max_leibniz_pairs=max_leibniz_pairs,
    )
    failures = [result for result in results if not result.passed]
    if failures:
        joined = '; '.join(
            f'{result.name}: {result.details}' for result in failures
        )
        raise RuntimeError(f'Correctness audit failed: {joined}')
    return results


__all__ = [
    'CheckResult',
    'assert_audit',
    'check_braided_leibniz',
    'check_degree_homogeneous',
    'check_differential_nilpotent',
    'check_elements',
    'check_local_confluence',
    'check_normal_form_idempotent',
    'check_relation_consistency',
    'check_relation_system',
    'check_degree_signature_stable',
    'run_audit',
]
