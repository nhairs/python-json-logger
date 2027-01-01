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
import os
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
        json_enable_cache: bool | None = None,
        **kwargs,
    ) -> None:
        """
        The formatter forwards `*args` and `**kwargs` to
        [BaseJsonFormatter][pythonjsonlogger.core.BaseJsonFormatter].

        Args:
            json_default: a function for encoding non-standard objects
            json_encoder: custom JSON encoder
            json_serializer: a [`json.dumps`](https://docs.python.org/3/library/json.html#json.dumps)-compatible callable
                that will be used to serialize the log record.
            json_indent: indent parameter for the `json_serializer`
            json_ensure_ascii: `ensure_ascii` parameter for the `json_serializer`
            json_enable_cache: Set to `True` to reuse the default `JsonEncoder` between records
                or `False` to disable caching. If omitted or `None`, caching is enabled only
                when `PYTHONJSONLOGGER_JSON_ENABLE_CACHE=1` at construction.
                Custom encoders, serializers and default callbacks bypass the cache.

        Warning:
            Cache invalidation is best effort. Replacing `json.dumps` or `JsonEncoder`
            at runtime can bypass a replacement serializer or reuse a stale encoder.
            Set `json_enable_cache=False` if you patch these objects or use options
            with custom behavior, such as an indent subclass.

        *Fixed in 3.0.1*: Corrected `json_serialiser` to `json_serializer`.

        *Changed in 4.0*: String import paths for `json_default`, `json_encoder`, and
        `json_serializer` are no longer resolved. Pass callables directly or use
        `ext://` references in `dictConfig`.

        *Changed in 4.3*: Added `json_enable_cache`.
        """
        super().__init__(*args, **kwargs)

        self.json_default = json_default
        self.json_encoder = json_encoder
        self.json_serializer = json_serializer
        self.json_indent = json_indent
        self.json_ensure_ascii = json_ensure_ascii
        if not self.json_encoder and not self.json_default:
            self.json_encoder = JsonEncoder
        self.json_enable_cache = (
            json_enable_cache
            if json_enable_cache is not None
            else os.environ.get("PYTHONJSONLOGGER_JSON_ENABLE_CACHE") == "1"
        )
        self._cached_encoder: JsonEncoder | None = None
        return

    def jsonify_log_record(self, log_data: core.LogData) -> str:
        """Returns a JSON string of the log data.

        *Changed in 4.0*: Renamed `log_record` to `log_data`.
        """
        # Read each option once because a subclass may supply it through a property.
        serializer = self.json_serializer
        default = self.json_default
        encoder_class = self.json_encoder

        # Use the cache only for the default serialization path. Custom encoders
        # can be stateful, and a cached encoder would keep old callbacks alive.
        if (
            self.json_enable_cache
            and encoder_class is JsonEncoder
            and serializer is json.dumps
            and default is None
        ):
            indent = self.json_indent
            ensure_ascii = self.json_ensure_ascii
            encoder = self._cached_encoder
            # Rebuild on first use or when options change. Compare by identity
            # to avoid calling user-defined equality methods.
            if (
                encoder is None
                or encoder.indent is not indent
                or encoder.ensure_ascii is not ensure_ascii
            ):
                encoder = JsonEncoder(indent=indent, ensure_ascii=ensure_ascii)
                # On a miss, use the new encoder for this record even if we cannot keep it.
                # Check exact types because subclasses and proxies can prevent pickling.
                indent_type = type(indent)
                cacheable_indent = indent is None or indent_type is str or indent_type is int
                ensure_ascii_type = type(ensure_ascii)
                if cacheable_indent and ensure_ascii_type is bool:
                    self._cached_encoder = encoder
            return encoder.encode(log_data)

        return serializer(
            log_data,
            default=default,
            cls=encoder_class,
            indent=self.json_indent,
            ensure_ascii=self.json_ensure_ascii,
        )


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
