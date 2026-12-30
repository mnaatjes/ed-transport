"""Standardized facade compliance tests (FAC-01, FAC-10)."""

from __future__ import annotations

from pathlib import Path

import ed_transport


def test_facade_invariants_fac01_fac10() -> None:
    """FAC-01 & FAC-10: __all__ is sorted, exports __version__, and has no cli_health stub."""
    assert "__version__" in ed_transport.__all__
    assert list(ed_transport.__all__) == sorted(ed_transport.__all__)
    cli_health = Path(ed_transport.__file__).parent / "adapters" / "driving" / "cli_health.py"
    assert not cli_health.exists()
