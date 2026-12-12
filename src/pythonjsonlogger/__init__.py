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
METEORJSON_AVAILABLE = utils.package_is_available("meteorjson")
ORJSON_AVAILABLE = METEORJSON_AVAILABLE or utils.package_is_available("orjson")
MSGSPEC_AVAILABLE = utils.package_is_available("msgspec")
