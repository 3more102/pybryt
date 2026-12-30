"""Regression tests for deduplication after construction from observations."""
import pytest

from pybryt.execution.memory_footprint import Event, MemoryFootprint, MemoryFootprintValue


@pytest.mark.parametrize("value", [42, "hello", [2, 3], {"key": 1}])
def test_add_to_constructed_footprint(value):
    footprint = MemoryFootprint.from_values(MemoryFootprintValue(value, 4, Event.LINE))
    footprint.add_value(value, 8, Event.RETURN)
    assert len(footprint) == 1
    assert footprint.get_value(0) == MemoryFootprintValue(value, 4, Event.LINE_AND_RETURN)


def test_existing_repeated_observations_preserved():
    footprint = MemoryFootprint.from_values(
        MemoryFootprintValue(42, 1, Event.LINE),
        MemoryFootprintValue(42, 2, Event.LINE),
    )
    footprint.add_value(42, 3, Event.RETURN)
    assert list(footprint) == [
        MemoryFootprintValue(42, 1, Event.LINE_AND_RETURN),
        MemoryFootprintValue(42, 2, Event.LINE),
    ]


def test_explicit_duplicates_and_new_values_still_allowed():
    footprint = MemoryFootprint.from_values(MemoryFootprintValue(42, 1, None))
    footprint.add_value(42, 2, allow_duplicates=True)
    footprint.add_value(55, 3)
    footprint.add_value(55, 4)
    assert [v.value for v in footprint] == [42, 42, 55]
