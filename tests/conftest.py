import pathlib
import sys

import pytest

# Ensure package is importable when tests are run from this repository root.
ROOT = pathlib.Path(__file__).resolve().parents[1]
PARENT = str(ROOT.parent)
if PARENT not in sys.path:
    sys.path.insert(0, PARENT)

from spdaot import config


@pytest.fixture(autouse=True)
def clear_spdaot_state():
    """Clear mutable global state between tests."""
    config.reset()
    yield
    config.reset()
