"""Regression tests for excluding custom models from unrelated annotations."""

import numpy as np

import pybryt
import pybryt.complexities as cplx
from pybryt.execution import MemoryFootprintValue


class FourthPower(cplx.complexity):
    @staticmethod
    def transform_n(n):
        return np.vstack((np.ones(len(n)), n.astype(float) ** 4)).T


def fourth_power_footprint(name):
    return pybryt.MemoryFootprint.from_values(*[
        MemoryFootprintValue(pybryt.TimeComplexityResult(name, n, 0, n ** 4), n, None)
        for n in range(1, 13)
    ])


def test_custom_model_does_not_leak_into_unrelated_default_annotation():
    model = FourthPower()
    ordinary = pybryt.TimeComplexity(cplx.linear, name="ordinary")
    custom = pybryt.TimeComplexity(model, name="custom")
    footprint = fourth_power_footprint("ordinary")
    before = ordinary.check(footprint).value
    old_models = list(ordinary.addl_complexities)
    try:
        assert custom.check(fourth_power_footprint("custom")).value is model
        assert ordinary.check(footprint).value is before
        assert ordinary.addl_complexities == old_models
    finally:
        # Keep tests isolated even when run against the legacy shared list.
        ordinary.addl_complexities[:] = old_models


def test_repeated_custom_checks_do_not_mutate_caller_candidate_list():
    supplied = [cplx.exponential]
    model = FourthPower()
    annotation = pybryt.TimeComplexity(model, name="custom", addl_complexities=supplied)
    footprint = fourth_power_footprint("custom")

    for _ in range(3):
        result = annotation.check(footprint)
        assert result.satisfied
        assert result.value is model

    assert annotation.addl_complexities == [cplx.exponential]
    assert supplied == [cplx.exponential]


def test_annotations_own_their_configured_candidate_lists():
    supplied = [cplx.exponential]
    a = pybryt.TimeComplexity(cplx.linear, name="a", addl_complexities=supplied)
    b = pybryt.TimeComplexity(cplx.linear, name="b", addl_complexities=supplied)

    a.addl_complexities.append(FourthPower())

    assert b.addl_complexities == [cplx.exponential]
    assert supplied == [cplx.exponential]
