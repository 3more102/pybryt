"""Ensure numeric sequence checks never accept broadcast-only matches."""
import pytest

from pybryt import Value


@pytest.mark.parametrize("reference,observed", [
    ([1], [1, 1]),
    ([1, 1], [1]),
    ((3,), (3, 3, 3)),
    ([2, 2], [[2, 2], [2, 2]]),
    ([5], [[5]]),
])
def test_numeric_sequence_shape_mismatch(reference, observed):
    assert not Value(reference, atol=0, rtol=0).check_against(observed)


@pytest.mark.parametrize("reference,observed,match", [
    ([1], [1], True),
    ([1, 2], (1, 2), True),
    ((1, 2), [1.01, 2.01], True),
    ([1, 2], [1, 3], False),
])
def test_numeric_sequence_same_shape(reference, observed, match):
    assert Value(reference, atol=0.02, rtol=0).check_against(observed) == match
