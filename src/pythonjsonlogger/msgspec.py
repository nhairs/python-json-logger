"""JSON Formatter using [`msgspec`](https://github.com/jcrist/msgspec)

*New in 3.1*

*Changed in 3.2*: Importing this module raises `MissingPackageError` if `msgspec`
is unavailable.
"""

### IMPORTS
### ============================================================================
## Future
from __future__ import annotations

## Standard Library
from typing import Any
from collections.abc import Callable

## Installed

## Application
from . import core
from . import defaults as d
from .utils import package_is_available

# We import msgspec after checking it is available
package_is_available("msgspec", throw_error=True)
import msgspec.json  # pylint: disable=wrong-import-position,wrong-import-order


### FUNCTIONS
### ============================================================================
def msgspec_default(obj: Any) -> Any:
    """Encode types that the backend does not handle directly.

    Formats exceptions by name and message, tracebacks as text, enum classes as lists
    of values and other classes by name. The backend handles enum members directly.
    For unknown objects, tries `str`, then `repr`, then `"__could_not_encode__"`.

    *Changed in 4.3*: Includes the exception's own notes.
    """
    if d.use_exception_default(obj):
        return d.exception_default(obj)
    if d.use_traceback_default(obj):
        return d.traceback_default(obj)
    if d.use_enum_default(obj):
        return d.enum_default(obj)
    if d.use_type_default(obj):
        return d.type_default(obj)
    return d.unknown_default(obj)


### CLASSES
### ============================================================================
class MsgspecFormatter(core.BaseJsonFormatter):
    """JSON formatter using [`msgspec.json.Encoder`](https://jcristharif.com/msgspec/api.html#msgspec.json.Encoder) for encoding.

    *New in 3.1*
    """

    def __init__(
        self,
        *args,
        json_default: Callable | None = msgspec_default,
        **kwargs,
    ) -> None:
        """
        Args:
            args: see [BaseJsonFormatter][pythonjsonlogger.core.BaseJsonFormatter]
            json_default: a function for encoding non-standard objects
            kwargs: see [BaseJsonFormatter][pythonjsonlogger.core.BaseJsonFormatter]

        *Changed in 4.0*: String import paths for `json_default` are no longer resolved.
        Pass a callable directly or use an `ext://` reference in `dictConfig`.
        """
        super().__init__(*args, **kwargs)

        self.json_default = json_default
        self._encoder = msgspec.json.Encoder(enc_hook=self.json_default)
        return

    def jsonify_log_record(self, log_data: core.LogData) -> str:
        """Returns a JSON string of the log data.

        *Changed in 4.0*: Renamed `log_record` to `log_data`.
        """
        return self._encoder.encode(log_data).decode("utf8")
