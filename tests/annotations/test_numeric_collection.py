"""Regression coverage for numeric container equality."""
import pytest
from pybryt import Value

@pytest.mark.parametrize("expected,observed,atol,rtol,result", [
    ({1,2},{3,4},0,0,False),
    ({1:2},{1:99},0,0,False),
    ({1:2},{},0,0,False),
    ({1:2},{1:2,3:4},0,0,False),
    ({1:2},{1:2.000001},0,0,False),
    ({1:2},{1:2.1},.11,0,True),
    ({1:2},{1:2.3},.11,0,False),
    ({100},{110},0,.11,True),
    ({100},{110},0,.095,False),
    ({100:200},{110:220},0,.11,True),
    ({100:200},{110:220},0,.095,False),
    ({1:2},{1:2},0,0,True),
    ({1,2},{1,2},0,0,True),
])
def test_numeric_collection_comparison(expected,observed,atol,rtol,result):
    assert Value(expected, atol=atol, rtol=rtol).check_against(observed) is result
