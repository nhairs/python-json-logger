"""Exceptions raised by Python JSON Logger.

*New in 3.2*
"""

### IMPORTS
### ============================================================================
## Future
from __future__ import annotations

## Standard Library

## Installed

## Application


### CLASSES
### ============================================================================
class PythonJsonLoggerError(Exception):
    """Base class for all Python JSON Logger exceptions."""


class MissingPackageError(ImportError, PythonJsonLoggerError):
    """An `ImportError` that identifies a missing package and optionally suggests an install extra.

    *New in 3.2*
    """

    def __init__(self, name: str, extras_name: str | None = None) -> None:
        msg = f"The {name!r} package is required but could not be found."
        if extras_name is not None:
            msg += f" It can be installed using 'python-json-logger[{extras_name}]'."
        super().__init__(msg)
        return
