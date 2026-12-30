"""Regression tests for value-sampling on modern memory footprints."""
from pybryt.execution.memory_footprint import MemoryFootprint
from pybryt.plagiarism import create_references, compare_implementations
from pybryt.student import StudentImplementation


def student(*values):
    footprint = MemoryFootprint()
    for i, value in enumerate(values):
        footprint.add_value(value, timestamp=i)
    return StudentImplementation.from_footprint(footprint)


def test_references_use_memory_footprint_values():
    refs = create_references([student(7, 11), student(13, 17)], frac=1, seed=42)
    assert len(refs) == 2
    assert [{a.value for a in ref.annotations} for ref in refs] == [{7, 11}, {13, 17}]
    assert refs[0].name != refs[1].name


def test_filter_none_is_optional():
    stu = student(None, 3)
    assert [a.value for a in create_references([stu], frac=1, seed=0)[0].annotations] == [3]
    assert {a.value for a in create_references([stu], frac=1, seed=0, filter_none=False)[0].annotations} == {None, 3}


def test_public_comparison_uses_reference_annotations():
    first, second = student(2, 4), student(4, 6)
    comparison = compare_implementations([first, second], frac=1, seed=4)
    assert len(comparison) == 2
    assert [arr.shape for arr in comparison] == [(2, 2), (2, 2)]
    assert [arr.sum(axis=1).tolist() for arr in comparison] == [[2, 1], [1, 2]]
    assert first.check_plagiarism([second], frac=1, seed=4).sum() == 1
