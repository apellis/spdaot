"""spdaot.tools

Utilities for relation finding and algebraic transforms.
"""

from __future__ import annotations

from math import ceil
from collections.abc import Iterable
from typing import Callable, Optional

from .element import Element
from .op import Op


def finite_set_exponential(base, exponent):
    """
    Yield all functions from a finite set ``exponent`` to ``base``.

    The order is recursive and deterministic over ``exponent``.
    """
    if not isinstance(base, Iterable) or not isinstance(exponent, Iterable):
        raise TypeError("base and exponent must be iterable")
    base = list(base)
    exponent = list(exponent)
    if not base:
        return
        yield  # pragma: no cover - iterator contract only
    if len(exponent) == 0:
        yield {}
        return

    head, *tail = exponent
    for val in base:
        for func in finite_set_exponential(base, tail):
            func = dict(func)
            func[head] = val
            yield func


def div_geometric(func1, func2, degree):
    """
    Compute ``func1 / (1 - func2)`` under grading assumptions.
    """
    if not isinstance(func1, Element) or not isinstance(func2, Element):
        raise TypeError("func1 and func2 must be Elements")
    if not callable(degree):
        raise TypeError("degree must be callable")

    zero = Element(0)
    if func1 == zero:
        return zero
    if func2 == zero:
        return func1

    func1_degrees = [degree(vw) for vw in func1]
    if not func1_degrees:
        return zero
    min_deg = min(func1_degrees)
    max_deg = max(func1_degrees)
    func2_min = min((degree(vw) for vw in func2 if func2[vw] != 0), default=None)
    if func2_min is None or func2_min <= 0:
        raise ValueError("degree(func2) must be positive on non-zero terms")

    max_exponent = int(ceil((max_deg - min_deg) / func2_min))

    ret = Element(0)
    running_power = Element(1)
    for _ in range(max_exponent + 1):
        ret += func1 * running_power
        running_power *= func2

    adjustment = Element(0)
    for vw in ret:
        if degree(vw) > max_deg:
            adjustment -= ret[vw] * Element(vw)
    ret += adjustment
    return ret


def _relation_search_terms(terms):
    if not terms:
        raise ValueError("terms must be non-empty")
    if all(isinstance(term, Op) for term in terms):
        return Op
    if all(isinstance(term, Element) for term in terms):
        return Element
    raise TypeError("terms must be all Element or all Op")


def relation_finder(terms, eltlist=None, scalarset=None, normalize=False,
                    verbose=False):
    """
    Search for linear relations among a finite family of terms.

    Returns a list of relations encoded as ``[(term, coeff), ...]`` with at
    least one non-zero coefficient.
    """
    if scalarset is None:
        scalarset = (0, 1)
    if len(scalarset) != len(set(scalarset)):
        raise ValueError("scalarset must have distinct values")

    terms = tuple(terms)
    term_type = _relation_search_terms(terms)
    if term_type is Op:
        if eltlist is None or not all(isinstance(elt, Element) for elt in eltlist):
            raise ValueError(
                "To call relation_finder() with Op terms, specify Element inputs "
                "in eltlist."
            )
    elif eltlist is not None:
        raise ValueError(
            "eltlist must be omitted when terms are Elements"
        )

    zero = Element(0)
    ret = []
    num_funcs = len(scalarset) ** len(terms)
    first_index = 0
    if verbose:
        print("relation search: testing {} candidates".format(num_funcs))

    if term_type is Op:
        # cache values
        value_cache = [[term(elt) for elt in eltlist] for term in terms]
        for total, scalar_tuple in enumerate(
                finite_set_exponential(scalarset, range(len(terms))), start=1):
            if total % 50 == 1 or total == 1:
                if verbose:
                    print("trying potential relation {} of {}".format(
                        total, num_funcs
                    ))
            if all(c == 0 for c in scalar_tuple.values()):
                continue
            if normalize and scalar_tuple.get(first_index) != 1:
                continue
            if all(sum(scalar_tuple[i] * value_cache[i][j]
                      for i in range(len(terms))) == zero
                   for j in range(len(eltlist))):
                ret.append([
                    (terms[key], scalar_tuple[key])
                    for key in scalar_tuple
                    if scalar_tuple[key] != 0
                ])
    else:
        for total, scalar_tuple in enumerate(
                finite_set_exponential(scalarset, range(len(terms))), start=1):
            if total % 50 == 1 or total == 1:
                if verbose:
                    print("trying potential relation {} of {}".format(
                        total, num_funcs
                    ))
            if all(c == 0 for c in scalar_tuple.values()):
                continue
            if normalize and scalar_tuple.get(first_index) != 1:
                continue
            if sum(scalar_tuple[key] * terms[key] for key in scalar_tuple) == zero:
                ret.append([
                    (terms[key], scalar_tuple[key])
                    for key in scalar_tuple
                    if scalar_tuple[key] != 0
                ])

    return ret


def relation_finder_ranked(
    terms,
    *,
    eltlist=None,
    scalarset=None,
    normalize=False,
    verbose=False,
    rank: Optional[Callable] = None,
    keep: Optional[int] = None,
):
    """Relation search with a simple rank-aware term ordering.

    The `rank` function is used to sort candidate terms prior to search. This
    is useful when you want short or low-complexity terms to be tested first.
    """
    if scalarset is None:
        scalarset = (0, 1)
    if rank is not None and not callable(rank):
        raise TypeError('rank must be callable')
    if keep is not None and keep < 0:
        raise ValueError('keep must be non-negative')
    if eltlist is not None and not all(isinstance(elt, Element) for elt in eltlist):
        raise TypeError("eltlist must be all Element")

    ordered_terms = list(terms)
    if rank is not None:
        ordered_terms = sorted(ordered_terms, key=rank)

    if keep is not None:
        ordered_terms = ordered_terms[:keep]

    return relation_finder(
        ordered_terms,
        eltlist=eltlist,
        scalarset=scalarset,
        normalize=normalize,
        verbose=verbose,
    )
