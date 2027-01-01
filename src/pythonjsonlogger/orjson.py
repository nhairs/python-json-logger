"""JSON Formatter using [orjson](https://github.com/ijl/orjson)

!!! warning
    Due to unpatched security vulnerabilities in orjson, it is recommended to use the drop-in
    replacement [meteorjson](https://github.com/trailofbits/meteorjson).

    See [Change Log](../../changelog.md) for details.

    Select meteorjson by setting `PYTHONJSONLOGGER_ORJSON_USE_METEORJSON=1` or
    by passing `OrjsonFormatter(use_meteorjson=True)`.

*New in 3.1*

*Changed in 3.2*: If `orjson` is required but unavailable, the library raises
[MissingPackageError][pythonjsonlogger.exception.MissingPackageError].
"""

### IMPORTS
### ============================================================================
## Future
from __future__ import annotations

## Standard Library
from collections.abc import Callable
import os
from types import ModuleType
from typing import Any
import warnings

## Installed

## Application
from . import core
from . import defaults as d
from .exception import MissingPackageError
from .utils import package_is_available


### FUNCTIONS
### ============================================================================
def orjson_default(obj: Any) -> Any:
    """Encode types that the backend does not handle directly.

    The [default encoding functions][pythonjsonlogger.defaults] handle exceptions,
    tracebacks, bytes, enums, and classes. Other objects use
    [unknown_default][pythonjsonlogger.defaults.unknown_default].
    """
    if d.use_exception_default(obj):
        return d.exception_default(obj)
    if d.use_traceback_default(obj):
        return d.traceback_default(obj)
    if d.use_bytes_default(obj):
        return d.bytes_default(obj)
    if d.use_enum_default(obj):
        return d.enum_default(obj)
    if d.use_type_default(obj):
        return d.type_default(obj)
    return d.unknown_default(obj)


### CLASSES
### ============================================================================
class OrjsonFormatter(core.BaseJsonFormatter):
    """JSON formatter using [orjson](https://github.com/ijl/orjson) or meteorjson for encoding.

    *New in 3.1*
    """

    def __init__(
        self,
        *args,
        json_default: Callable | None = orjson_default,
        json_indent: bool = False,
        use_meteorjson: bool | None = None,
        suppress_orjson_warning: bool | None = None,
        **kwargs,
    ) -> None:
        """
        Args:
            args: see [BaseJsonFormatter][pythonjsonlogger.core.BaseJsonFormatter]
            json_default: a function for encoding non-standard objects
            json_indent: indent output with 2 spaces.
            use_meteorjson: Set to `True` to require meteorjson or `False` to prefer orjson
                and fall back to meteorjson if orjson is unavailable. If omitted or `None`,
                only `PYTHONJSONLOGGER_ORJSON_USE_METEORJSON=1` requires meteorjson.
            suppress_orjson_warning: Set to `True` to suppress the orjson warning or `False`
                to allow it. If omitted or `None`, only
                `PYTHONJSONLOGGER_ORJSON_SUPPRESS_WARNING=1` suppresses the warning.
            kwargs: see [BaseJsonFormatter][pythonjsonlogger.core.BaseJsonFormatter]

        Raises:
            MissingPackageError: when a required backend package is missing.

        *Changed in 4.0*: String import paths for `json_default` are no longer resolved.
        Pass a callable directly or use an `ext://` reference in `dictConfig`.

        *Changed in 4.3*: Use `use_meteorjson` to select meteorjson. By default the
        formatter prefers orjson and falls back to meteorjson if orjson is unavailable.
        Attempting to use orjson emits a warning unless `suppress_orjson_warning` is set.
        """
        super().__init__(*args, **kwargs)

        self.json_default = json_default
        self.json_indent = json_indent
        if use_meteorjson is None:
            use_meteorjson = os.environ.get("PYTHONJSONLOGGER_ORJSON_USE_METEORJSON") == "1"
        if suppress_orjson_warning is None:
            suppress_orjson_warning = (
                os.environ.get("PYTHONJSONLOGGER_ORJSON_SUPPRESS_WARNING") == "1"
            )
        self.orjson = self._select_orjson_module(use_meteorjson, suppress_orjson_warning)
        return

    def _select_orjson_module(
        self, use_meteorjson: bool, suppress_orjson_warning: bool
    ) -> ModuleType:
        """Select the orjson-compatible backend."""
        if use_meteorjson:
            package_is_available("meteorjson", throw_error=True)
            import meteorjson  # pylint: disable=import-outside-toplevel

            return meteorjson

        if package_is_available("orjson"):
            self._orjson_warning(suppress_orjson_warning)
            import orjson  # pylint: disable=import-outside-toplevel

            return orjson

        if package_is_available("meteorjson"):
            # meteorjson is installed and orjson is not, assume the user wants to use meteorjson.
            import meteorjson  # pylint: disable=import-outside-toplevel

            return meteorjson

        self._orjson_warning(suppress_orjson_warning)
        raise MissingPackageError("orjson")

    @staticmethod
    def _orjson_warning(suppress_orjson_warning: bool) -> None:
        if not suppress_orjson_warning:
            warnings.warn(
                'orjson has unpatched security vulnerbilities. It is recommended to use meteorjson instead. See https://nhairs.github.io/python-json-logger/latest/changelog for details. Supress this warning by setting `OrjsonFormatter(suppress_orjson_warning=True)` or environment `PYTHONJSONLOGGER_ORJSON_SUPPRESS_WARNING="1"`.',
                stacklevel=4,
            )
        return

    def jsonify_log_record(self, log_data: core.LogData) -> str:
        """Returns a JSON string of the log data.

        *Changed in 4.0*: Renamed `log_record` to `log_data`.
        """
        opt = self.orjson.OPT_NON_STR_KEYS
        if self.json_indent:
            opt |= self.orjson.OPT_INDENT_2

        return self.orjson.dumps(log_data, default=self.json_default, option=opt).decode("utf8")
