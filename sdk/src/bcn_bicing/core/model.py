"""What every model of an answer is built on."""

from typing import Any

from pydantic import BaseModel, ConfigDict, model_validator
from pydantic.alias_generators import to_camel


class ProviderModel(BaseModel):
    """The base of every model that keeps a provider's own shape.

    Providers often send null where they mean nothing, so null counts as missing: an optional
    field gets its default, such as an empty list, and a required one is still an error.
    """

    model_config = ConfigDict(frozen=True, populate_by_name=True, hide_input_in_errors=True)

    @model_validator(mode="before")
    @classmethod
    def _null_is_missing(cls, value: Any) -> Any:
        if isinstance(value, dict):
            return {key: item for key, item in value.items() if item is not None}
        return value


class AppModel(ProviderModel):
    """The base for the routes behind the official app: SMOU's, and Bicing's account routes.

    They write names like ``planName``, which this reads into fields like ``plan_name``.
    """

    model_config = ConfigDict(alias_generator=to_camel)
