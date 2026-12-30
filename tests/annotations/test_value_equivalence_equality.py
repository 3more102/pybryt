import operator

import pytest

from pybryt import Annotation, Collection, Value


def always_equal(a, b):
    return True


@pytest.fixture(autouse=True)
def reset_annotations():
    Annotation.reset_tracked_annotations()
    yield
    Annotation.reset_tracked_annotations()


@pytest.mark.parametrize('first_fn,second_fn,expected', [
    (None, None, True),
    (operator.eq, operator.eq, True),
    (always_equal, always_equal, True),
    (operator.eq, always_equal, False),
    (always_equal, operator.eq, False),
    (None, always_equal, False),
    (always_equal, None, False),
])
def test_value_equality_includes_comparison_function(first_fn, second_fn, expected):
    first = Value(3, name='answer', equivalence_fn=first_fn)
    second = Value(3, name='answer', equivalence_fn=second_fn)
    assert (first == second) is expected

    # Composite annotation equality must retain the distinction as well.
    assert (Collection(first, name='collection') == Collection(second, name='collection')) is expected


def test_equal_values_can_have_distinct_assessment_rules():
    exact = Value(3, name='answer', equivalence_fn=operator.eq)
    permissive = Value(3, name='answer', equivalence_fn=always_equal)
    assert not exact.check_against(4)
    assert permissive.check_against(4)
    assert exact != permissive
