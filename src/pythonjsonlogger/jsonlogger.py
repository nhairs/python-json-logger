"""Stub module retained for compatibility.

*Deprecated in 3.1*: Import `JsonFormatter` and `JsonEncoder` from
`pythonjsonlogger.json`. Import `RESERVED_ATTRS` and `merge_record_extra` from
`pythonjsonlogger.core`. This module does not export `merge_record_extra`.

*Changed in 3.2.1*: Restored support for `import pythonjsonlogger.jsonlogger`.
"""

# pylint: disable=wrong-import-position,unused-import

import warnings

## Throw warning
warnings.warn(
    "pythonjsonlogger.jsonlogger has been moved to pythonjsonlogger.json",
    DeprecationWarning,
)

## Import names
from .json import JsonFormatter, JsonEncoder
from .core import RESERVED_ATTRS
