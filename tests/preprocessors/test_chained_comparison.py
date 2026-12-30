"""Preserve Python's lazy evaluation for comparison chains."""
import nbformat
import pytest

from pybryt.preprocessors import IntermediateVariablePreprocessor


def evaluate(code, preprocess=False):
    if preprocess:
        nb = nbformat.v4.new_notebook(
            cells=[nbformat.v4.new_code_cell(code)])
        code = IntermediateVariablePreprocessor().preprocess(nb).cells[0].source
    scope = {}
    exec(code, scope)
    return scope["result"], scope["events"]


@pytest.mark.parametrize("expression", [
    "record(3) < record(2) < record(1)",
    "record(1) < record(2) < record(3)",
    "record(1) < record(2) > record(3) < record(4)",
    "record(4) > record(3) > record(2) > record(1)",
    "record(3) < record(2) < explode()",
    "record(3) < (record(1) + record(1)) < explode()",
])
def test_chain_matches_python_evaluation(expression):
    code = """
events = []
def record(v):
    events.append(v)
    return v
def explode():
    raise RuntimeError('unreachable')
result = %s
""" % expression
    assert evaluate(code, preprocess=True) == evaluate(code)


def test_single_comparison_still_tracks_intermediates():
    code = "result = f(2) < f(3)"
    nb = nbformat.v4.new_notebook(cells=[nbformat.v4.new_code_cell(code)])
    out = IntermediateVariablePreprocessor().preprocess(nb).cells[0].source
    assert "var_" in out
