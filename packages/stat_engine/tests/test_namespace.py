from stat_engine import METHODS
from stat_engine.frequentist import VERSION


def test_registry():
    assert VERSION in METHODS and len(METHODS) == len(set(METHODS))
