"""Regression for import annotations on combined cached student work."""
import pytest

from pybryt import ForbidImport, RequireImport, StudentImplementation
from pybryt.execution import MemoryFootprint


@pytest.mark.parametrize("partitions", [
    (("math",), ("json",)),
    (("math", "json"), ("json",)),
    ((), ("math", "json"), ()),
])
def test_combined_student_import_annotations(partitions):
    footprints = []
    for modules in partitions:
        footprint = MemoryFootprint()
        footprint.add_imports(*modules)
        footprints.append(footprint)
    implementations = [StudentImplementation.from_footprint(fp) for fp in footprints]

    combined = StudentImplementation.combine(implementations)
    assert combined.footprint.imports == {"math", "json"}
    assert RequireImport("math").check(combined.footprint).satisfied
    assert not ForbidImport("json").check(combined.footprint).satisfied
    assert ForbidImport("itertools").check(combined.footprint).satisfied
    assert [fp.imports for fp in footprints] == [set(part) for part in partitions]
    combined.footprint.add_imports("itertools")
    assert [fp.imports for fp in footprints] == [set(part) for part in partitions]


def test_empty_combination_imports():
    assert MemoryFootprint.combine().imports == set()
