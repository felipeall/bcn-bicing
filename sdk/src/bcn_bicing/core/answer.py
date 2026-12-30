"""Reads JSON as the type we expect."""

from functools import cache
from typing import Any

from pydantic import TypeAdapter, ValidationError, create_model

from ..errors import BicingDataError


def read_json(
    body: bytes, type_: Any, inside: tuple[str, ...], *, address: str, personal: bool
) -> Any:
    """Return what is ``inside`` the JSON, or raise BicingDataError.

    The error for personal data says where the problem is, but not the value.
    """
    try:
        found = _adapter(type_, inside).validate_json(body)
    except ValidationError as error:
        if not personal:
            raise BicingDataError(f"Unexpected data from {address}: {error}") from error
        errors = error.errors(include_url=False, include_input=False)
    else:
        for key in inside:
            found = getattr(found, key)
        return found
    # Raised out here so that it does not keep Pydantic's error, which holds the values.
    problems = "; ".join(
        f"{'.'.join(map(str, e['loc'])) or 'body'}: {e['msg']}" for e in errors[:5]
    )
    more = f"; and {len(errors) - 5} more" if len(errors) > 5 else ""
    raise BicingDataError(f"Unexpected data from {address}: {problems}{more}")


# Building one is slow, and there is one for each route.
@cache
def _adapter(type_: Any, inside: tuple[str, ...]) -> TypeAdapter[Any]:
    for key in reversed(inside):
        fields: dict[str, Any] = {key: (type_, ...)}
        type_ = create_model("Answer", **fields)
    return TypeAdapter(type_)
