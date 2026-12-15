### IMPORTS
### ============================================================================
## Future
from __future__ import annotations

## Standard Library
import importlib
import sys

## Installed
import pytest

## Application
import pythonjsonlogger

### TESTS
### ============================================================================
if pythonjsonlogger.ORJSON_AVAILABLE:
    from pythonjsonlogger.orjson import OrjsonFormatter  # pylint: disable=import-outside-toplevel

    def test_orjson_uses_orjson():
        assert OrjsonFormatter().orjson.__name__ == "orjson"
        return

    def test_orjson_warning(monkeypatch: pytest.MonkeyPatch):
        monkeypatch.delenv("PYTHONJSONLOGGER_ORJSON_SUPPRESS_WARNING", raising=False)
        with pytest.warns(match="orjson has unpatched security vulnerbilities."):
            OrjsonFormatter()
        return

    def test_orjson_warning_suppressed(recwarn: pytest.WarningsRecorder):
        OrjsonFormatter(suppress_orjson_warning=True)
        assert len(recwarn) == 0
        return

    def test_orjson_warning_suppressed_environment(
        monkeypatch: pytest.MonkeyPatch,
        recwarn: pytest.WarningsRecorder,
    ):
        monkeypatch.setenv("PYTHONJSONLOGGER_ORJSON_SUPPRESS_WARNING", "1")
        OrjsonFormatter(suppress_orjson_warning=False)
        assert len(recwarn) == 0
        return


if pythonjsonlogger.METEORJSON_AVAILABLE:
    from pythonjsonlogger.orjson import OrjsonFormatter  # pylint: disable=import-outside-toplevel

    def test_meteorjson_uses_meteorjson():
        assert OrjsonFormatter(use_meteorjson=True).orjson.__name__ == "meteorjson"
        return

    def test_meteorjson_uses_meteorjson_environment(monkeypatch: pytest.MonkeyPatch):
        monkeypatch.setenv("PYTHONJSONLOGGER_ORJSON_USE_METEORJSON", "1")
        assert OrjsonFormatter().orjson.__name__ == "meteorjson"
        return
