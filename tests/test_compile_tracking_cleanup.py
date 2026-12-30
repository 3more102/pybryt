"""Reference compilation must not leak partially compiled annotations."""

import nbformat
import pytest

from pybryt import Annotation, ReferenceImplementation, Value


@pytest.mark.parametrize("kind,exception", [
    ("script", RuntimeError),
    ("notebook", RuntimeError),
    ("missing-name", ValueError),
    ("system-exit", SystemExit),
])
def test_compile_clears_partial_annotations_on_failure(tmp_path, kind, exception):
    source = "from pybryt import Value\nValue(10)\nValue(20)\n"
    if kind in ("notebook", "script"):
        source += "raise RuntimeError('intentional test failure')\n"
    elif kind == "system-exit":
        source += "raise SystemExit(7)\n"
    if kind in ("notebook", "missing-name"):
        target = nbformat.v4.new_notebook(cells=[nbformat.v4.new_code_cell(source)])
    else:
        target = tmp_path / "failing.py"
        target.write_text(source)
        target = str(target)

    try:
        with pytest.raises(exception):
            ReferenceImplementation.compile(target)
        assert not Annotation.get_tracked_annotations()
        assert Value(30).name == "Annotation 1"
    finally:
        Annotation.reset_tracked_annotations()


def test_successful_compile_keeps_reference_but_resets_tracking(tmp_path):
    target = tmp_path / "good.py"
    target.write_text("from pybryt import Value\nValue(10)\nValue(20)\n")
    try:
        result = ReferenceImplementation.compile(str(target))
        assert [ann.value for ann in result.annotations] == [10, 20]
        assert not Annotation.get_tracked_annotations()
        assert Value(30).name == "Annotation 1"
    finally:
        Annotation.reset_tracked_annotations()
