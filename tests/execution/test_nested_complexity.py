"""Nested complexity blocks must not resume value collection early."""

import pytest

from pybryt.execution import check_time_complexity, create_collector, TimeComplexityResult
from pybryt.execution.complexity import is_complexity_tracing_enabled

from .utils import generate_mocked_frame


@pytest.mark.parametrize("raise_inner", [False, True])
def test_nested_complexity_keeps_collection_suspended(raise_inner):
    footprint, collect = create_collector()
    frame = generate_mocked_frame("<ipython-abc-123>", "example", 1)
    assert not is_complexity_tracing_enabled()

    with check_time_complexity("outer", 10):
        collect(frame, "return", "outer-before")
        try:
            with check_time_complexity("inner", 5):
                collect(frame, "return", "inner")
                if raise_inner:
                    raise ValueError("inner")
        except ValueError:
            assert raise_inner
        collect(frame, "return", "outer-after")
        assert is_complexity_tracing_enabled()

    assert not is_complexity_tracing_enabled()
    collect(frame, "return", "outside")
    values = [entry.value for entry in footprint]
    results = [value for value in values if isinstance(value, TimeComplexityResult)]
    assert [result.name for result in results] == ["inner", "outer"]
    assert [result.stop - result.start for result in results] == [1, 3]
    assert [value for value in values if not isinstance(value, TimeComplexityResult)] == ["outside"]
