"""XOR exposes the same documented metadata arguments as other relations."""
import pytest

import pybryt


@pytest.mark.parametrize("present", [(), (31,), (47,), (31, 47)])
def test_xor_forwards_annotation_metadata(present):
    pybryt.Annotation.reset_tracked_annotations()
    try:
        left, right = pybryt.Value(31), pybryt.Value(47)
        metadata = dict(name="exactly one", group="choice", limit=2,
                        success_message="one found", failure_message="not one")
        annotation = pybryt.XorAnnotation(left, right, **metadata)
        footprint = pybryt.MemoryFootprint()
        for step, value in enumerate(present):
            footprint.add_value(value, timestamp=step)
        result = annotation.check(footprint)
        expected = len(present) == 1
        assert result.satisfied == expected
        assert annotation.children == (left, right)
        assert all(annotation.to_dict()[key] == value for key, value in metadata.items())
        assert result.messages[-1].name == metadata["name"]
        assert result.messages[-1].message == (
            metadata["success_message"] if expected else metadata["failure_message"])
        assert pybryt.Annotation.get_tracked_annotations() == [annotation]
    finally:
        pybryt.Annotation.reset_tracked_annotations()


def test_operator_xor_default_metadata_unchanged():
    pybryt.Annotation.reset_tracked_annotations()
    try:
        left, right = pybryt.Value(31), pybryt.Value(47)
        annotation = left ^ right
        assert annotation.name == "Annotation 3"
        assert annotation.group is None
        assert annotation.limit is None
        assert annotation.children == (left, right)
    finally:
        pybryt.Annotation.reset_tracked_annotations()
