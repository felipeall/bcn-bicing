"""Kinds of value that several models share."""

from datetime import UTC, datetime
from typing import Annotated

from pydantic import AfterValidator, BeforeValidator, Field

# Bicing sends some dates in UTC without saying so.
UTCDatetime = Annotated[
    datetime, AfterValidator(lambda value: value if value.tzinfo else value.replace(tzinfo=UTC))
]

# Travels in a header, where a space or line break would be an error that shows the secret.
Secret = Annotated[str, Field(pattern=r"^[!-~]+$")]

# Account routes send station IDs as numbers, but ours are always text.
StationId = Annotated[str, BeforeValidator(lambda v: str(v) if isinstance(v, int) else v)]
