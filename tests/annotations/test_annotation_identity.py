import pytest
import pybryt

@pytest.fixture(autouse=True)
def reset_annotations():
    pybryt.Annotation.reset_tracked_annotations()
    yield
    pybryt.Annotation.reset_tracked_annotations()

@pytest.mark.parametrize("method", ["and", "or", "xor", "not", "before", "collection", "add"])
def test_consumes_only_the_selected_child(method):
    first = pybryt.Value(5, name="same")
    second = pybryt.Value(5, name="same")
    assert first == second and first is not second
    other = pybryt.Value(9, name="other")
    if method == "and":
        composite = second & other
    elif method == "or":
        composite = second | other
    elif method == "xor":
        composite = second ^ other
    elif method == "not":
        composite = ~second
    elif method == "before":
        composite = second.before(other)
    elif method == "collection":
        composite = pybryt.Collection(second, other)
    else:
        composite = pybryt.Collection(other)
        composite.add(second)
    actual = pybryt.Annotation.get_tracked_annotations()
    expected = [first, other, composite] if method == "not" else [first, composite]
    assert list(map(id, actual)) == list(map(id, expected))


def test_reusing_untracked_child_does_not_consume_equal_annotation():
    first = pybryt.Value(5, name="same")
    nested = pybryt.Collection(first)
    independent = pybryt.Value(5, name="same")
    other = pybryt.Value(9, name="other")
    composite = first.before(other)
    assert list(map(id, pybryt.Annotation.get_tracked_annotations())) == list(map(id, [nested, independent, composite]))
