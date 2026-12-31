"""JSON formatter using the standard library's `json` for encoding.

Module contains the `JsonFormatter` and a custom `JsonEncoder` which supports a greater
variety of types.

*Changed in 3.1*: Moved `JsonFormatter` and `JsonEncoder` here from `pythonjsonlogger.jsonlogger`.

*Deprecated in 3.1*: Use `pythonjsonlogger.core.RESERVED_ATTRS` in place of
`pythonjsonlogger.json.RESERVED_ATTRS`.
"""

### IMPORTS
### ============================================================================
## Future
from __future__ import annotations

## Standard Library
import datetime
import json
from typing import Any
from collections.abc import Callable
import warnings

## Application
from . import core
from . import defaults as d


### CLASSES
### ============================================================================
class JsonEncoder(json.JSONEncoder):
    """A custom encoder extending [json.JSONEncoder](https://docs.python.org/3/library/json.html#json.JSONEncoder)"""

    def default(self, o: Any) -> Any:
        """Convert an object that the standard JSON encoder cannot serialize.

        *Changed in 3.1*: Added special handling for bytes, dataclass instances,
        enum members and classes, and `BaseException` instances. See the
        [default encoding functions][pythonjsonlogger.defaults], including the
        [fallback for unknown objects][pythonjsonlogger.defaults.unknown_default].

        *Changed in 4.3*: Includes the exception's own notes.
        """
        if d.use_datetime_any(o):
            return self.format_datetime_obj(o)

        if d.use_exception_default(o):
            return d.exception_default(o)

        if d.use_traceback_default(o):
            return d.traceback_default(o)

        if d.use_enum_default(o):
            return d.enum_default(o)

        if d.use_bytes_default(o):
            return d.bytes_default(o)

        if d.use_dataclass_default(o):
            return d.dataclass_default(o)

        if d.use_type_default(o):
            return d.type_default(o)

        try:
            return super().default(o)
        except TypeError:
            return d.unknown_default(o)

    def format_datetime_obj(self, o: datetime.time | datetime.date | datetime.datetime) -> str:
        """Format datetime objects found in `self.default`

        This allows subclasses to change the datetime format without understanding the
        internals of the default method.
        """
        return d.datetime_any(o)


class JsonFormatter(core.BaseJsonFormatter):
    """JSON formatter using the standard library's [`json`](https://docs.python.org/3/library/json.html) for encoding"""

    def __init__(
        self,
        *args,
        json_default: Callable | None = None,
        json_encoder: Callable | None = None,
        json_serializer: Callable = json.dumps,
        json_indent: int | str | None = None,
        json_ensure_ascii: bool = True,
        **kwargs,
    ) -> None:
        """
        Args:
            args: see [BaseJsonFormatter][pythonjsonlogger.core.BaseJsonFormatter]
            json_default: a function for encoding non-standard objects
            json_encoder: custom JSON encoder
            json_serializer: a [`json.dumps`](https://docs.python.org/3/library/json.html#json.dumps)-compatible callable
                that will be used to serialize the log record.
            json_indent: indent parameter for the `json_serializer`
            json_ensure_ascii: `ensure_ascii` parameter for the `json_serializer`
            kwargs: see [BaseJsonFormatter][pythonjsonlogger.core.BaseJsonFormatter]

        *Fixed in 3.0.1*: Corrected `json_serialiser` to `json_serializer`.

        *Changed in 4.0*: String import paths for `json_default`, `json_encoder`, and
        `json_serializer` are no longer resolved. Pass callables directly or use
        `ext://` references in `dictConfig`.
        """
        super().__init__(*args, **kwargs)

        self.json_default = json_default
        self.json_encoder = json_encoder
        self.json_serializer = json_serializer
        self.json_indent = json_indent
        self.json_ensure_ascii = json_ensure_ascii
        if not self.json_encoder and not self.json_default:
            self.json_encoder = JsonEncoder
        self._cached_encoder: tuple[Any, Any, Any, Any, json.JSONEncoder] | None = None
        return

    def jsonify_log_record(self, log_data: core.LogData) -> str:
        """Returns a JSON string of the log data.

        *Changed in 4.0*: Renamed `log_record` to `log_data`.
        """
        json_encoder = self.json_encoder
        json_serializer = self.json_serializer
        # json.dumps creates a new encoder for each call. Reuse one instead, but not for a custom
        # encoder class, as its instances may have state.
        if (json_encoder is JsonEncoder or json_encoder is None) and json_serializer is json.dumps:
            return self._get_encoder(json_encoder or json.JSONEncoder).encode(log_data)

        return json_serializer(
            log_data,
            default=self.json_default,
            cls=json_encoder,
            indent=self.json_indent,
            ensure_ascii=self.json_ensure_ascii,
        )

    def _get_encoder(self, encoder_class: type[json.JSONEncoder]) -> json.JSONEncoder:
        """Get the encoder for the current options, which can change after `__init__`."""
        default = self.json_default
        indent = self.json_indent
        ensure_ascii = self.json_ensure_ascii

        cached = self._cached_encoder
        # Compare by identity, as equal values such as 1 and 1.0 can give different encoders
        if (
            cached is None
            or cached[0] is not encoder_class
            or cached[1] is not default
            or cached[2] is not indent
            or cached[3] is not ensure_ascii
        ):
            encoder = encoder_class(default=default, indent=indent, ensure_ascii=ensure_ascii)
            cached = self._cached_encoder = (encoder_class, default, indent, ensure_ascii, encoder)
        return cached[4]


### DEPRECATED COMPATIBILITY
### ============================================================================
def __getattr__(name: str):
    if name == "RESERVED_ATTRS":
        warnings.warn(
            "RESERVED_ATTRS has been moved to pythonjsonlogger.core",
            DeprecationWarning,
        )
        return core.RESERVED_ATTRS
    raise AttributeError(f"module {__name__} has no attribute {name}")
