"""spdaot.element

The module implements linear combinations of :class:`VariableWord` objects.
"""

from __future__ import annotations

from collections import defaultdict
from itertools import combinations_with_replacement, product
from numbers import Number

from . import config
from .variable import Variable, VariableWord
from .relation import Relation


def make_poly_family(*args, **kwargs):
    """Create a family of (possibly invertible) q-commuting variables.

    Each positional argument is interpreted as a variable name (``str``) or
    :class:`Variable`.  ``commute`` should be a scalar or a callable returning a
    scalar for a pair of variables.
    """
    variables = tuple(Variable(x) if isinstance(x, str) else x for x in args)

    inverses = bool(kwargs.get('inverses', False))
    commute = kwargs.get('commute', 1)

    if isinstance(commute, Number):
        def com(_x, _y):
            return commute
    elif callable(commute):
        def com(x, y):
            return commute(x, y)
    else:
        raise TypeError("commute must be a number, callable, or omitted")

    inverse_variables = tuple(
        Variable(v.name if isinstance(v, Variable) else v, make_inverse=True)
        for v in variables) if inverses else tuple()

    if inverses:
        for x, xi in zip(variables, inverse_variables):
            config.relations[x * xi] = Relation(x * xi, (1, VariableWord()))
            config.relations[xi * x] = Relation(xi * x, (1, VariableWord()))

    for i in range(len(args)):
        for j in range(i + 1, len(args)):
            x, y = variables[i], variables[j]
            config.relations[y * x] = Relation(y * x, (com(x, y), x * y))
            if inverses:
                xi, yi = inverse_variables[i], inverse_variables[j]
                config.relations[yi * xi] = Relation(yi * xi, (com(x, y), xi * yi))
                cinv = 1 / com(x, y)
                cinv = int(cinv) if float(cinv).is_integer() else cinv
                config.relations[y * xi] = Relation(y * xi, (cinv, xi * y))
                config.relations[yi * x] = Relation(yi * x, (cinv, x * yi))

    return tuple(Element(v) for v in variables) + tuple(
        Element(v) for v in inverse_variables)


def make_grothendieck_family(*args, max_degree, beta=1):
    """Create a Grothendieck-style weakly increasing word family.

    Returns `(G_0, G_1, ..., G_max_degree)` where

    * `G_0 = 1`
    * `G_k` is a weighted sum of weakly increasing words of length `k`.

    The weight for a tuple of repeated indices is `beta^(k - #distinct indices)`,
    matching the familiar set-valued (Grothendieck-like) multiplicity convention.
    """
    if not isinstance(max_degree, int) or max_degree < 0:
        raise ValueError("max_degree must be a non-negative integer")

    variables = tuple(Variable(x) if isinstance(x, str) else x for x in args)
    if not variables:
        raise TypeError("at least one variable is required")
    if any(not isinstance(v, Variable) for v in variables):
        raise TypeError("all variables must be Variable or variable names")

    def _word_weight(indices):
        # Duplicates contribute beta powers, e.g. x,x contributes beta.
        return beta ** (len(indices) - len(set(indices)))

    family = [Element(1)]
    for degree in range(1, max_degree + 1):
        terms = {}
        for indices in combinations_with_replacement(range(len(variables)), degree):
            word = variables[indices[0]]
            for index in indices[1:]:
                word = word * variables[index]
            coeff = _word_weight(indices)
            if coeff == 0:
                continue
            terms[word] = terms.get(word, 0) + coeff
        family.append(Element(terms))

    return tuple(family)


def add_central_variable(newvar):
    """Register a new variable that commutes with all currently known variables."""
    if isinstance(newvar, str):
        newvar = Variable(newvar)
    elif not isinstance(newvar, Variable):
        raise TypeError("newvar must be a Variable or string")

    for varname in list(config.variables):
        if newvar.name != varname:
            Relation(VariableWord(varname, newvar),
                     (1, VariableWord(newvar, varname)))
    return Element(newvar)


class Element:
    """Linear combination of variable words."""

    def __init__(self, terms=None, coeff_initializer=int):
        self.terms = defaultdict(coeff_initializer)
        self._coeff_initializer = coeff_initializer
        if not callable(coeff_initializer):
            raise TypeError("coeff_initializer must be callable")

        if terms is None:
            raw_terms = {}
        elif isinstance(terms, dict):
            raw_terms = terms
        elif isinstance(terms, tuple) or isinstance(terms, list):
            raw_terms = {t: 1 for t in terms}
        elif isinstance(terms, VariableWord):
            raw_terms = {terms: 1}
        elif isinstance(terms, Variable):
            raw_terms = {VariableWord(terms): 1}
        elif isinstance(terms, str):
            raw_terms = {VariableWord(terms): 1}
        elif isinstance(terms, Number):
            raw_terms = {VariableWord(): terms}
        else:
            raise TypeError

        for varword in raw_terms:
            coefficient = raw_terms[varword]
            if isinstance(varword, VariableWord):
                vw = varword
            elif isinstance(varword, Variable) or isinstance(varword, str):
                vw = VariableWord(varword)
            else:
                raise TypeError
            self.terms[vw] = coefficient

        self._simplify()

    def __add__(self, other):
        if isinstance(other, Element):
            terms = defaultdict(self._coeff_initializer)
            keys = set(self.terms).union(other.terms)
            for vw in keys:
                coeff = self.terms[vw] + other.terms[vw]
                if coeff != 0:
                    terms[vw] = coeff
            return Element(terms, coeff_initializer=self._coeff_initializer)
        if isinstance(other, VariableWord) or isinstance(other, Variable):
            return self + Element(other)
        if isinstance(other, Number):
            return self + Element(other)
        return NotImplemented

    def __radd__(self, other):
        if isinstance(other, (VariableWord, Variable, Number)):
            return self + other
        return NotImplemented

    def __sub__(self, other):
        return self + (-1 * other)

    def __rsub__(self, other):
        return other + (-1 * self)

    def __mul__(self, other):
        if isinstance(other, Element):
            ret = Element(coeff_initializer=self._coeff_initializer)
            for vw1, vw2 in product(self.terms, other.terms):
                ret.terms[vw1 * vw2] += self.terms[vw1] * other.terms[vw2]
            ret._simplify()
            return ret
        if isinstance(other, VariableWord) or isinstance(other, Variable):
            return self * Element(other, coeff_initializer=self._coeff_initializer)
        if isinstance(other, Number):
            return self * Element(other, coeff_initializer=self._coeff_initializer)
        return NotImplemented

    def __rmul__(self, other):
        if isinstance(other, (VariableWord, Variable)):
            return Element(other, coeff_initializer=self._coeff_initializer) * self
        if isinstance(other, Number):
            return Element(other, coeff_initializer=self._coeff_initializer) * self
        return NotImplemented

    def __pow__(self, n):
        if not isinstance(n, int):
            return NotImplemented
        if n < 0:
            return NotImplemented
        ret = Element(1, coeff_initializer=self._coeff_initializer)
        for _ in range(n):
            ret = ret * self
        return ret

    def __eq__(self, other):
        if isinstance(other, Element):
            rhs = other
        elif isinstance(other, VariableWord) or isinstance(other, Variable):
            rhs = Element(other)
        elif isinstance(other, Number):
            rhs = Element(other)
        else:
            return NotImplemented
        words = set(self.terms).union(rhs.terms)
        return all(self[vw] == rhs[vw] for vw in words)

    def __getitem__(self, index):
        if isinstance(index, VariableWord):
            return self.terms[index]
        if isinstance(index, Variable):
            return self[VariableWord(index)]
        if index == 1:
            return self[VariableWord()]
        if isinstance(index, Element):
            index_vw = index.as_vw()
            if index_vw:
                return self[index_vw]
        return NotImplemented

    def __str__(self):
        one = VariableWord()
        if not self.terms:
            return '0'
        return config.print_options['addsep'].join(
            [str(self[key]) + config.print_options['mulsep'] +
             (str(key) if key != one else '')
             for key in self.terms])

    def __repr__(self):
        one = VariableWord()
        if not self.terms:
            return '0'
        return config.print_options['addsep'].join(
            [repr(self[key]) + (repr(key) if key != one else '')
             for key in self.terms])

    def __iter__(self):
        for vw in self.terms:
            yield vw

    def __neg__(self):
        return self * -1

    def _add_terms(self, *args):
        """Add the given ``(coeff, VariableWord)`` terms to ``self.terms``."""
        for varword, coeff in args:
            if not isinstance(coeff, Number):
                raise TypeError
            if isinstance(varword, VariableWord):
                self.terms[varword] += coeff
            elif isinstance(varword, Variable):
                self.terms[VariableWord(varword)] += coeff
            else:
                raise TypeError

    def transform(self, old, new, scale_func=lambda x: 1, swap=False):
        """Rename all variables according to ``old`` and ``new`` and rescale."""
        newterms = defaultdict(self._coeff_initializer)
        for key in self.terms:
            scale_factor = key.scale_by_factors(scale_func)
            newkey = key.copy()
            newkey.transform(old, new, swap=swap)
            newterms[newkey] += self.terms[key] * scale_factor
        self.terms = newterms
        self._simplify()

    def as_vw(self):
        """Return the sole word if the element is monomial with coefficient 1."""
        nonzero_terms = [key for key in self.terms if self.terms[key] != 0]
        if len(nonzero_terms) != 1:
            return False
        if self.terms[nonzero_terms[0]] != 1:
            return False
        return nonzero_terms[0]

    def copy(self):
        from copy import deepcopy
        return Element(deepcopy(self.terms),
                       coeff_initializer=self._coeff_initializer)

    def _terms_signature(self):
        return tuple(sorted(
            (key._tuplify(), self.terms[key]) for key in self.terms
            if self.terms[key] != 0
        ))

    def _simplify(self, max_steps=None):
        max_steps = config.rewrite_max_steps if max_steps is None else max_steps
        steps = 0
        seen = set()

        while True:
            if steps > max_steps:
                raise RuntimeError(
                    f"Simplification did not converge after {steps} steps")
            steps += 1
            made_simplification = False

            signature = self._terms_signature()
            if signature in seen:
                raise RuntimeError("Relation simplification entered a loop")
            if self.terms:
                seen.add(signature)

            for term_vw, rel_vw in product(self.terms, list(config.relations)):
                if self.terms[term_vw] == 0:
                    continue
                before, during, after = term_vw.split_on_sub(*rel_vw._w)
                if during:
                    changes = defaultdict(self._coeff_initializer)
                    before_vw = VariableWord(*before)
                    after_vw = VariableWord(*after)
                    changes[before_vw * rel_vw * after_vw] -= self.terms[term_vw]
                    for coeff, varword in config.relations[rel_vw].rhs:
                        changes[before_vw * varword * after_vw] += (
                            coeff * self.terms[term_vw]
                        )
                    self._add_terms(*changes.items())
                    made_simplification = True
                    break

            if not made_simplification:
                break

            self.terms = defaultdict(self._coeff_initializer, {
                key: val for key, val in self.terms.items() if val != 0
            })
