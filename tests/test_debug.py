"""Tests for debug mode"""

from pybryt import debug_mode, disable_debug_mode, enable_debug_mode
from pybryt.debug import _debug_mode_enabled


def test_debug_mode():
    """
    Test that the debug mode controllers correctly enable and disable debug mode.
    """
    enable_debug_mode()
    assert _debug_mode_enabled()
    disable_debug_mode()
    assert not _debug_mode_enabled()

    with debug_mode():
        assert _debug_mode_enabled()
    assert not _debug_mode_enabled()

    enable_debug_mode()
    with debug_mode():
        assert _debug_mode_enabled()
    assert not _debug_mode_enabled()


def test_debug_mode_disables_on_exception():
    """The global flag is disabled even when the context body fails."""
    import pytest

    for initially_enabled in (False, True):
        try:
            if initially_enabled:
                enable_debug_mode()
            else:
                disable_debug_mode()
            error = RuntimeError("original error")
            with pytest.raises(RuntimeError) as exc:
                with debug_mode():
                    assert _debug_mode_enabled()
                    raise error
            assert exc.value is error
            assert not _debug_mode_enabled()
        finally:
            disable_debug_mode()


def test_debug_mode_exception_does_not_change_value_annotation_behavior():
    """A later annotation should not unexpectedly run in debug mode."""
    import pytest
    from pybryt import Value

    try:
        with pytest.raises(RuntimeError):
            with debug_mode():
                raise RuntimeError("aborted grading")
        def failed_equivalence(*args):
            raise ValueError("cannot compare")
        assert not Value(1, equivalence_fn=failed_equivalence).check_against(2)
    finally:
        disable_debug_mode()
