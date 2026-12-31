"""JSON formatters for Python logging."""

### IMPORTS
### ============================================================================
## Future

## Standard Library
import warnings

## Installed

## Application
from . import json
from . import utils

### CONSTANTS
### ============================================================================
ORJSON_AVAILABLE = utils.package_is_available("orjson")
"""Whether `orjson` is available for import.

*New in 3.1*

*Changed in 3.2*: Checks availability without importing the package.
"""
METEORJSON_AVAILABLE = utils.package_is_available("meteorjson")
"""Whether `meteorjson` is available for import.

*New in 4.3*
"""
MSGSPEC_AVAILABLE = utils.package_is_available("msgspec")
"""Whether `msgspec` is available for import.

*New in 3.1*

*Changed in 3.2*: Checks availability without importing the package.
"""
