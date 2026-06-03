"""spdaot.variable

Core variable types used by the spdaot algebra engine.

Classes:
    Variable: named variable in the algebra.
    VariableWord: ordered word in known variables.
"""

from __future__ import annotations

from copy import deepcopy
from itertools import groupby
from numbers import Number

from . import config
from .exceptions import InvalidVariableName, UnknownVariableName, VariableNameCollision
from .frosting import prod


def _exp_str(string: str, exponent: int) -> str:
    """Return a string representing ``string`` to the ``exponent`` power."""
    if not isinstance(string, str) or not isinstance(exponent, int):
        raise TypeError
    if exponent < 1:
        raise ValueError("exponent must be at least 1")
    if exponent == 1:
        return string
    return f'{string}^{exponent}'


class Variable:
    """Class for named variables."""

    def __init__(self, name: str, deg=0, register=False, make_inverse=False):
        """Initialize name and degree and register in :mod:`spdaot.config`.

        Parameters
        ----------
        name:
            String name for the variable.
        deg:
            Optional degree metadata.
        register:
            If True, variable-name collisions raise ``VariableNameCollision``.
        make_inverse:
            If True, create the inverse name instead of ``name``.
        """
        if not isinstance(name, str):
            raise TypeError("variable name must be a string")
        if not name.isalnum():
            raise InvalidVariableName(
                "variable names must be non-empty alphanumeric strings")

        self.name = name
        self.deg = deg
        if make_inverse:
            self.name = self._inverse_name()
            self.deg = self._inverse_deg()

        try:
            self._register()
        except VariableNameCollision:
            if register:
                raise

    def __eq__(self, other):
        if isinstance(other, Variable):
            return self.name == other.name
        if isinstance(other, str):
            return self.name == other
        return False

    def __str__(self) -> str:
        return self.name.replace('@', 'i')

    def __repr__(self) -> str:
        return self.__str__()

    def __hash__(self) -> int:
        return hash(self.name)

    def __mul__(self, other):
        """Return a :class:`VariableWord` representing concatenation."""
        if isinstance(other, Variable):
            return VariableWord(self, other)
        if isinstance(other, VariableWord):
            return VariableWord(self, *other._w)
        return NotImplemented

    def _register(self):
        """Register this variable in :mod:`spdaot.config.variables`."""
        if self.name in config.variables:
            raise VariableNameCollision(f"Variable '{self.name}' already exists")
        config.variables[self.name] = self

    def element(self):
        """Return an :class:`~spdaot.element.Element` for this variable."""
        from .element import Element  # local import avoids cycle at module load
        return Element(self)

    def transform(self, old, new, swap=False) -> bool:
        """Rename this variable from ``old`` to ``new``.

        Returns ``True`` if a change occurs, else ``False``.
        """
        if isinstance(old, Variable):
            old = old.name
        if isinstance(new, Variable):
            new = new.name
        if self.name == old:
            self.name = new
            return True
        if self.name == new and swap:
            self.name = old
            return True
        return False

    def _inverse_name(self):
        """Return the would-be inverse variable name."""
        if self.name.endswith('@'):
            return self.name[:-1]
        return self.name + '@'

    def _inverse_deg(self):
        """Return the degree of the would-be inverse."""
        return self.deg * -1

    def inverse(self):
        """Return a registered inverse variable if available, else ``None``."""
        if self._is_inverse():
            return config.variables.get(self.name[:-1])
        return config.variables.get(self._inverse_name())

    def _is_inverse(self):
        """Return whether this variable is marked as an inverse."""
        return self.name.endswith('@')


class VariableWord:
    """Class for a word in known variables."""

    def __init__(self, *word):
        """Initialize the word from ``str``, :class:`Variable`, or words."""
        self._w = []

        for var in word:
            if isinstance(var, VariableWord):
                # copy all factors from nested words
                self._w.extend(var._w)
            elif isinstance(var, str):
                varname = var
            elif isinstance(var, Variable):
                varname = var.name
            else:
                raise TypeError("VariableWord entries must be Variable, str, or "
                                "VariableWord")
            if not isinstance(var, VariableWord):
                if varname in config.variables:
                    self._w.append(varname)
                else:
                    raise UnknownVariableName(
                        f"Unknown variable '{varname}'; register variables first.")

    def __getitem__(self, index):
        return self._w[index]

    def __iter__(self):
        return iter(self._w)

    def __mul__(self, other):
        """Concatenate ``self`` and ``other``."""
        if isinstance(other, VariableWord):
            return VariableWord(*self._w + other._w)
        if isinstance(other, Variable):
            return VariableWord(*(self._w + [other.name]))
        if isinstance(other, str):
            return VariableWord(*(self._w + [other]))
        return NotImplemented

    def __rmul__(self, other):
        """Concatenate ``other`` and ``self``."""
        if isinstance(other, VariableWord):
            return VariableWord(*(other._w + self._w))
        if isinstance(other, Variable):
            return VariableWord(*([other.name] + self._w))
        if isinstance(other, str):
            return VariableWord(*([other] + self._w))
        return NotImplemented

    def __eq__(self, other):
        return isinstance(other, VariableWord) and self._w == other._w

    def __ne__(self, other):
        return not self == other

    def __str__(self):
        if config.print_options['use_exponents']:
            exp_form = (_exp_str(x, len(list(y)))
                        for (x, y) in groupby(self._w))
            return config.print_options['mulsep'].join(exp_form).replace('@', 'i')
        if len(self._w) > 0:
            return config.print_options['mulsep'].join(self._w).replace('@', 'i')
        return "1"

    def __repr__(self):
        return str(self)

    def __hash__(self):
        return hash(self._tuplify())

    def __len__(self):
        return len(self._w)

    def _tuplify(self):
        return tuple(v for v in self._w)

    def transform(self, old, new, swap=False):
        """Rename each occurrence of ``old`` to ``new`` in-place."""
        if isinstance(old, Variable):
            old = old.name
        if isinstance(new, Variable):
            new = new.name
        for i in range(len(self._w)):
            if self._w[i] == old:
                self._w[i] = new
            elif self._w[i] == new and swap:
                self._w[i] = old

    def copy(self):
        """Return a copy of this word."""
        return VariableWord(*deepcopy(self._w))

    def split_on_sub(self, *subword):
        """Find a subword and return ``(before, during, after)``."""
        if len(subword) == 0:
            return [], [], self._w
        for i in range(len(self._w) - len(subword) + 1):
            if subword[0] == self._w[i] and \
                    list(subword) == self._w[i:i + len(subword)]:
                return self._w[:i], self._w[i:i + len(subword)], \
                    self._w[i + len(subword):]
        return None, None, None

    def scale_by_factors(self, scalar_func):
        """Return product of ``scalar_func(v)`` over symbols in the word."""
        if not callable(scalar_func):
            raise TypeError("scalar_func must be callable")
        if len(self._w) == 0:
            return 1
        return prod(*(scalar_func(v) for v in self))

    def degree(self):
        """Return a degree if variables expose ``deg``; otherwise 0."""
        total = 0
        for v in self._w:
            var = config.variables.get(v)
            if var is not None and isinstance(var.deg, Number):
                total += var.deg
            elif var is not None and var.deg is not None:
                total += var.deg
        return total
