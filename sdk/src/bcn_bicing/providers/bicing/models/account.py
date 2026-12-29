"""The Bicing account, its cards and its plans."""

from pydantic import AliasChoices, Field

from ...._core.model import AppModel
from ...._core.types import UTCDatetime


class Key(AppModel):
    """A Bicing card or virtual key.

    ``msnbc`` and ``msnemb`` are Bicing's names for its two codes. We do not know their meaning.
    """

    msnbc: str | None = None
    msnemb: str | None = None
    type: str | None = None
    activation_status: str | None = None


class Subscription(AppModel):
    id: int = Field(validation_alias=AliasChoices("id", "subscriptionId"))
    plan_id: int
    plan_name: str | None = None
    type: str | None = None
    status: str | None = None
    start_time: UTCDatetime | None = None
    end_time: UTCDatetime | None = None
    auto_renew: bool | None = None
    max_bikes: int | None = None


class Profile(AppModel):
    """A Bicing account, and what it may do right now."""

    id: int
    username: str | None = None
    email: str | None = None
    phone_number: str | None = None
    plan: Subscription | None = None
    keys: list[Key] = []
    virtual_key: str | None = None
    suspended: bool | None = None
    can_reserve: bool | None = None
    can_rent: bool | None = None
    can_rent_ebike: bool | None = Field(default=None, validation_alias="canRentElectrical")
    must_update_credit_card: bool | None = None
    has_pending_checkout: bool | None = None
