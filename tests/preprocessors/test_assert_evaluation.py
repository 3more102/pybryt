"""Assert predicates and failure messages keep Python's evaluation semantics."""
import nbformat
import pytest

from pybryt.preprocessors.intermediate_variables import IntermediateVariablePreprocessor


@pytest.mark.parametrize("condition", [False, True])
@pytest.mark.parametrize("optimize", [0, 1, 2])
@pytest.mark.parametrize("nested", [False, True])
def test_assert_evaluation(condition, optimize, nested):
    source = """
events = []
def phase(test):
    events.append("condition")
    return test

def message():
    events.append("message")
    return "failure"
"""
    stmt = "assert phase(CONDITION) + 0, message()"
    if nested:
        stmt = "if CONDITION or not CONDITION:\n    " + stmt
    source += "\n" + stmt

    nb = nbformat.v4.new_notebook(cells=[nbformat.v4.new_code_cell(source)])
    transformed = IntermediateVariablePreprocessor().preprocess(nb).cells[0].source

    def run(code):
        namespace = {"CONDITION": condition}
        try:
            exec(compile(code, "<cell>", "exec", optimize=optimize), namespace)
        except AssertionError as exc:
            error = exc.args
        else:
            error = None
        return namespace["events"], error

    assert run(transformed) == run(source)


def test_unrelated_intermediate_calls_still_traced():
    source = "result = str(len([1, 2]))"
    nb = nbformat.v4.new_notebook(cells=[nbformat.v4.new_code_cell(source)])
    transformed = IntermediateVariablePreprocessor().preprocess(nb).cells[0].source
    scope = {}
    exec(transformed, scope)
    assert scope["result"] == "2"
    assert any(key.startswith("var_") and value == 2 for key, value in scope.items())
