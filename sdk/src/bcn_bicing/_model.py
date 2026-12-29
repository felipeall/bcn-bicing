from typing import Any

from pydantic import BaseModel, ConfigDict, model_validator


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
