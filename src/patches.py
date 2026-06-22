"""Project-wide import-time patches."""

import warnings

from starlette.exceptions import StarletteDeprecationWarning

# starlette-admin 0.16.1 still imports HTTP_422_UNPROCESSABLE_ENTITY (deprecated in
# Starlette). Remove after https://github.com/jowilf/starlette-admin/issues/721
warnings.filterwarnings(
    "ignore",
    message=".*HTTP_422_UNPROCESSABLE_ENTITY.*",
    category=StarletteDeprecationWarning,
)
