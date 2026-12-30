"""Integer-array tolerance checks must not wrap or discard tolerance."""
import numpy as np
import pytest
from pybryt import Value


@pytest.mark.parametrize("dtype,reference,observed,atol,rtol,expected", [
    (np.uint8, [255], [254], 1, 0, True),
    (np.uint8, [0], [1], 1, 0, True),
    (np.int8, [-128], [-127], 1, 0, True),
    (np.int8, [127], [126], 1, 0, True),
    (np.int16, [10], [11], 0, .1, True),
    (np.int64, [2**63 - 1], [2**63 - 2], 0, 0, False),
    (np.uint64, [2**64 - 1], [2**64 - 2], 1, 0, True),
    (np.int64, [-2**63], [-2**63 + 1], 1, 0, True),
    (np.int64, [0, 10], [0, 11], 1, 0, True),
    (np.int64, [0, 10], [0, 12], 1, 0, False),
])
def test_integer_array_tolerance(dtype, reference, observed, atol, rtol, expected):
    annotation = Value(np.array(reference, dtype=dtype), atol=atol, rtol=rtol)
    assert annotation.check_against(np.array(observed, dtype=dtype)) == expected


def test_integer_array_shape_stays_exact():
    annotation = Value(np.array([1], dtype=np.uint8), atol=1, rtol=0)
    assert not annotation.check_against(np.array([[1]], dtype=np.uint8))
