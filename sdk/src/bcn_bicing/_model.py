from datetime import UTC, datetime
from typing import Annotated, Any

from pydantic import AfterValidator, BaseModel, BeforeValidator, ConfigDict, Field, model_validator
from pydantic.alias_generators import to_camel

# Bicing sends some dates in UTC without saying so.
UTCDatetime = Annotated[
    datetime, AfterValidator(lambda value: value if value.tzinfo else value.replace(tzinfo=UTC))
]


# Travels in a header, where a space or line break would be an error that shows the secret.
Secret = Annotated[str, Field(pattern=r"^[!-~]+$")]


# Account routes send station IDs as numbers, but ours are always text.
StationId = Annotated[str, BeforeValidator(lambda v: str(v) if isinstance(v, int) else v)]


class SourceModel(BaseModel):
    """The base of every model that keeps a source's own shape.

    Sources often send null where they mean nothing, so null counts as missing: an optional
    field gets its default, such as an empty list, and a required one is still an error.
    """

    model_config = ConfigDict(frozen=True, populate_by_name=True, hide_input_in_errors=True)

    @model_validator(mode="before")
    @classmethod
    def _null_is_missing(cls, value: Any) -> Any:
        if isinstance(value, dict):
            return {key: item for key, item in value.items() if item is not None}
        return value


class AppModel(SourceModel):
    """The base for the routes behind the official app: SMOU's, and Bicing's account routes.

    They write names like ``planName``, which this reads into fields like ``plan_name``.
    """

    model_config = ConfigDict(alias_generator=to_camel)
