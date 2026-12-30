import sys

import pytest

from pybryt import InitialCondition
from pybryt.execution import MemoryFootprint


def test_resolve_long_alias_chain():
    size = sys.getrecursionlimit() + 20
    vals = {str(i): InitialCondition(str(i + 1)) for i in range(size)}
    vals[str(size)] = 17

    footprint = MemoryFootprint()
    footprint.set_initial_conditions(vals)
    assert InitialCondition("0").supply_footprint(footprint) == 17


@pytest.mark.parametrize("names", [("a",), ("a", "b"), ("a", "b", "c")])
def test_cyclic_aliases_report_value_error(names):
    vals = dict(zip(names, [InitialCondition(name) for name in (*names[1:], names[0])]))
    with pytest.raises(ValueError, match="Cyclic initial condition"):
        InitialCondition(names[0]).supply_values(vals)


def test_alias_can_end_in_nontrivial_transformation():
    values = {"a": InitialCondition("b"), "b": InitialCondition("c") * 3, "c": 7}
    assert InitialCondition("a").supply_values(values) == 21


def test_same_name_expression_is_not_cyclic():
    condition = InitialCondition("a")
    assert (condition + condition).supply_values({"a": 11}) == 22


def test_missing_alias_reports_missing_name():
    with pytest.raises(ValueError, match="key 'b'"):
        InitialCondition("a").supply_values({"a": InitialCondition("b")})
