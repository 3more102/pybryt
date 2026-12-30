"""Chaining membership clauses must preserve all prior constraints."""

import pytest

from pybryt import structural


@pytest.mark.parametrize("value,expected", [
    ([1, 2], True),
    ([1], False),
    ([2], False),
    ([], False),
    ([1, 2, 3], True),
])
def test_contains_clauses_accumulate(value, expected):
    first = structural.list().contains_(1)
    second = first.contains_(2)
    assert (second == value) is expected
    assert (first == value) is (1 in value)


def test_empty_clause_preserves_previous_membership():
    first = structural.list().contains_(1)
    second = first.contains_()
    assert second == [1]
    assert second != []
    assert first != []
