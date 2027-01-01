### IMPORTS
### ============================================================================
## Future
from __future__ import annotations

## Standard Library
import sys

## Installed
import pytest

## Application
import pythonjsonlogger
from pythonjsonlogger.exception import MissingPackageError
from pythonjsonlogger.orjson import OrjsonFormatter


def set_environment(monkeypatch: pytest.MonkeyPatch, name: str, value: str | None) -> None:
    if value is None:
        monkeypatch.delenv(name, raising=False)
    else:
        monkeypatch.setenv(name, value)
    return


### TESTS
### ============================================================================
if pythonjsonlogger.ORJSON_AVAILABLE:

    @pytest.mark.parametrize("value", [None, "0", "1", "true"])
    @pytest.mark.parametrize("option", ["omitted", None, True, False])
    def test_orjson_warning(
        monkeypatch: pytest.MonkeyPatch,
        value: str | None,
        option: bool | str | None,
        recwarn: pytest.WarningsRecorder,
    ) -> None:
        monkeypatch.delenv("PYTHONJSONLOGGER_ORJSON_USE_METEORJSON", raising=False)
        set_environment(monkeypatch, "PYTHONJSONLOGGER_ORJSON_SUPPRESS_WARNING", value)
        if isinstance(option, str):
            formatter = OrjsonFormatter()
        else:
            formatter = OrjsonFormatter(suppress_orjson_warning=option)

        assert formatter.orjson.__name__ == "orjson"
        suppressed = option if isinstance(option, bool) else value == "1"
        if suppressed:
            assert len(recwarn) == 0
        else:
            assert "orjson has unpatched" in str(recwarn.pop(UserWarning).message)
        return


if pythonjsonlogger.ORJSON_AVAILABLE and pythonjsonlogger.METEORJSON_AVAILABLE:

    @pytest.mark.parametrize("value", [None, "0", "1", "true"])
    @pytest.mark.parametrize("option", ["omitted", None, True, False])
    def test_backend_selection(
        monkeypatch: pytest.MonkeyPatch, value: str | None, option: bool | str | None
    ) -> None:
        set_environment(monkeypatch, "PYTHONJSONLOGGER_ORJSON_USE_METEORJSON", value)
        monkeypatch.setenv("PYTHONJSONLOGGER_ORJSON_SUPPRESS_WARNING", "1")
        if isinstance(option, str):
            formatter = OrjsonFormatter()
        else:
            formatter = OrjsonFormatter(use_meteorjson=option)

        use_meteorjson = option if isinstance(option, bool) else value == "1"
        assert formatter.orjson.__name__ == ("meteorjson" if use_meteorjson else "orjson")
        return


if pythonjsonlogger.METEORJSON_AVAILABLE:

    @pytest.mark.parametrize("value", [None, "0", "true"])
    def test_meteorjson_fallback(
        monkeypatch: pytest.MonkeyPatch, recwarn: pytest.WarningsRecorder, value: str | None
    ) -> None:
        monkeypatch.setitem(sys.modules, "orjson", None)
        set_environment(monkeypatch, "PYTHONJSONLOGGER_ORJSON_USE_METEORJSON", value)
        assert OrjsonFormatter(suppress_orjson_warning=False).orjson.__name__ == "meteorjson"
        assert (
            OrjsonFormatter(use_meteorjson=None, suppress_orjson_warning=False).orjson.__name__
            == "meteorjson"
        )
        assert len(recwarn) == 0
        return

    @pytest.mark.parametrize("value", [None, "0", "1"])
    def test_explicit_orjson_disables_fallback(
        monkeypatch: pytest.MonkeyPatch, value: str | None
    ) -> None:
        monkeypatch.setitem(sys.modules, "orjson", None)
        set_environment(monkeypatch, "PYTHONJSONLOGGER_ORJSON_USE_METEORJSON", value)
        with pytest.raises(MissingPackageError, match="orjson"):
            OrjsonFormatter(use_meteorjson=False, suppress_orjson_warning=True)
        return
