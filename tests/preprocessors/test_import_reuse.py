"""Regression coverage for independent notebook import metadata."""
import nbformat
import pytest

from pybryt.preprocessors import ImportFindingPreprocessor, NotebookPreprocessor


def notebook(*cells):
    return nbformat.v4.new_notebook(cells=[nbformat.v4.new_code_cell(c) for c in cells])


def test_imports_replaced_on_reuse():
    finder = ImportFindingPreprocessor()
    first = notebook("import os", "import sys")
    second = notebook("import math")
    assert finder.preprocess(first) is first
    assert finder.imports == {"os", "sys"}
    assert finder.preprocess(second) is second
    assert finder.imports == {"math"}
    finder.preprocess(notebook())
    assert finder.imports == set()


def test_pipeline_reports_current_notebook():
    processor = NotebookPreprocessor()
    processor.preprocess(notebook("import math"))
    processor.preprocess(notebook("x = 1"))
    assert processor.get_imports() == set()


def test_failed_notebook_does_not_publish_partial_imports():
    finder = ImportFindingPreprocessor()
    finder.preprocess(notebook("import math"))
    with pytest.raises(SyntaxError):
        finder.preprocess(notebook("import os", "if:"))
    assert finder.imports == {"math"}
