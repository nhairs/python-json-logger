"""JSON Formatter using [orjson](https://github.com/ijl/orjson)

!!! warning
    Due to unpatched security vulnerabilities in orjson, it is recommended to use the drop-in
    replacement [meteorjson](https://github.com/trailofbits/meteorjson).

    See [Change Log](../../changelog.md) for details.

    Select meteorjson by setting `PYTHONJSONLOGGER_ORJSON_USE_METEORJSON=1` or
    by passing `OrjsonFormatter(use_meteorjson=True)`.

*New in 3.1*

*Changed in 3.2*: Importing this module raised `MissingPackageError` if `orjson`
was unavailable.

*Changed in 4.3*: The formatter checks for the selected package at construction
time. Importing this module no longer requires either backend.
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

    Formats exceptions by name and message, tracebacks as text, enum classes as lists
    of values and other classes by name. Encodes bytes as URL-safe Base64 and
    enum members by value.
    For unknown objects, tries `str`, then `repr`, then `"__could_not_encode__"`.

    *Changed in 4.3*: Includes the exception's own notes.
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
        use_meteorjson: bool = False,
        suppress_orjson_warning: bool = False,
        **kwargs,
    ) -> None:
        """
        Args:
            args: see [BaseJsonFormatter][pythonjsonlogger.core.BaseJsonFormatter]
            json_default: a function for encoding non-standard objects
            json_indent: indent output with 2 spaces.
            use_meteorjson: use meteorjson instead of orjson. Also enabled by the environment
                variable `PYTHONJSONLOGGER_ORJSON_USE_METEORJSON=1`.
            suppress_orjson_warning: Suppress warnings when using orjson. Also enabled by the
                environment variable `PYTHONJSONLOGGER_ORJSON_SUPPRESS_WARNING="1"`.
            kwargs: see [BaseJsonFormatter][pythonjsonlogger.core.BaseJsonFormatter]

        Raises:
            MissingPackageError: If meteorjson is requested but unavailable, or neither
                backend is installed.

        *Changed in 4.0*: String import paths for `json_default` are no longer resolved.
        Pass a callable directly or use an `ext://` reference in `dictConfig`.

        *Changed in 4.3*: Use `use_meteorjson` to select meteorjson. By default the
        formatter prefers orjson and falls back to meteorjson if orjson is unavailable.
        Attempting to use orjson emits a warning unless `suppress_orjson_warning` is set.
        """
        super().__init__(*args, **kwargs)

        self.json_default = json_default
        self.json_indent = json_indent
        self.orjson = self._select_orjson_module(use_meteorjson, suppress_orjson_warning)
        return

    def _select_orjson_module(
        self, use_meteorjson: bool, suppress_orjson_warning: bool
    ) -> ModuleType:
        """Select the Orjson compatible module to use. Arguments same as __init__."""
        if use_meteorjson or os.environ.get("PYTHONJSONLOGGER_ORJSON_USE_METEORJSON") == "1":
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
        if (
            not suppress_orjson_warning
            and os.environ.get("PYTHONJSONLOGGER_ORJSON_SUPPRESS_WARNING") != "1"
        ):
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
