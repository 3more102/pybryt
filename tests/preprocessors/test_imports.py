"""Tests for the imports preprocessor"""

import nbformat

from textwrap import dedent

from pybryt.preprocessors import ImportFindingPreprocessor


def test_preprocessor():
    """
    """
    nb = nbformat.v4.new_notebook()
    nb.cells.append(nbformat.v4.new_code_cell(dedent("""\
        import numpy
        import pandas as pd
        from random import choice
        from itertools import chain as c
        import statsmodels.api
        exec("import tqdm")
    """)))

    ifp = ImportFindingPreprocessor()

    nb2 = ifp.preprocess(nb)
    assert nb2 is nb
    assert ifp.imports == {"numpy", "pandas", "random", "itertools", "statsmodels"}


def test_dotted_absolute_from_imports_include_top_level_package():
    from pybryt.annotations.import_ import ForbidImport, RequireImport
    from pybryt.execution.memory_footprint import MemoryFootprint

    nb = nbformat.v4.new_notebook(cells=[
        nbformat.v4.new_code_cell("from email.mime.text import MIMEText"),
        nbformat.v4.new_code_cell("from xml.etree import ElementTree as ET"),
        nbformat.v4.new_code_cell("import json.decoder"),
    ])
    finder = ImportFindingPreprocessor()
    assert finder.preprocess(nb) is nb
    assert finder.imports == {"email", "email.mime.text", "xml", "xml.etree", "json"}

    footprint = MemoryFootprint()
    footprint.add_imports(*finder.imports)
    for module in ("email", "email.mime.text", "xml", "xml.etree", "json"):
        assert RequireImport(module).check(footprint).satisfied
        assert not ForbidImport(module).check(footprint).satisfied
