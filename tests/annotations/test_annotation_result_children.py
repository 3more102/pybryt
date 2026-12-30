"""Annotation results must not share omitted child-result lists."""

import pybryt
from pybryt.annotations.annotation import AnnotationResult
from pybryt.execution import MemoryFootprint


def test_default_children_are_result_local():
    footprint = MemoryFootprint()
    footprint.add_value(42, timestamp=3)
    left = pybryt.Value(42, name="left").check(footprint)
    independent = AnnotationResult(None, pybryt.Value(99, name="independent"))
    child = AnnotationResult(True, pybryt.Value(7), value=7, timestamp=50, children=[])
    try:
        left.children.append(child)
        assert independent.children == []
        assert not independent.satisfied
        assert independent.satisfied_at == -1
        assert independent.value is None
        assert len(independent.messages) == 1
    finally:
        left.children.clear()


def test_explicit_child_list_is_preserved():
    annotation = pybryt.Value(42)
    child = AnnotationResult(True, annotation, value=42, timestamp=9)
    children = [child]
    result = AnnotationResult(None, annotation, children=children)
    assert result.children is children
    assert result.satisfied
    assert result.satisfied_at == 9
    assert result.value == 42
