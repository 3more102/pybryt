"""The intermediate-variable pass must keep evaluations in their own suite."""

import nbformat
import pytest

from pybryt.preprocessors import IntermediateVariablePreprocessor


@pytest.mark.parametrize("statement", [
    "for _ in range(3):\n    if stop:\n        break\nelse:\n    record('for-else')",
    "while count:\n    count -= 1\n    if stop:\n        break\nelse:\n    record('while-else')",
    "try:\n    if stop:\n        raise ValueError\nexcept ValueError:\n    record('except')\nelse:\n    record('try-else')\nfinally:\n    record('finally')",
])
@pytest.mark.parametrize("stop", [False, True])
def test_alternate_statement_suite(statement, stop):
    source = "count = 3\n" + statement
    nb = nbformat.v4.new_notebook(cells=[nbformat.v4.new_code_cell(source)])
    transformed = IntermediateVariablePreprocessor().preprocess(nb).cells[0].source

    def run(code):
        events = []
        exec(compile(code, "<notebook>", "exec"), {"record": events.append, "stop": stop})
        return events

    assert run(transformed) == run(source)
