"""A signed-in account."""

from pydantic import AwareDatetime, BaseModel, ConfigDict, Field

from ._core.types import Secret


class Session(BaseModel):
    """A signed-in SMOU account. Whoever has it can use the account, so store it like a password.

    The tokens are hidden when it is printed, but included by ``model_dump`` so it can be saved.
    """

    model_config = ConfigDict(frozen=True, hide_input_in_errors=True)

    user_id: int
    access_token: Secret = Field(repr=False)
    refresh_token: Secret | None = Field(default=None, repr=False)
    expires_at: AwareDatetime
