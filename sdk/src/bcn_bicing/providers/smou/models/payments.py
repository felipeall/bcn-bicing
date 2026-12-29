"""What was charged, what is owed, and what was bought."""

from typing import Any

from pydantic import AliasChoices, AwareDatetime, Field

from ...._core.model import AppModel
from ...._core.types import UTCDatetime


class Unpaid(AppModel):
    """What is owed to one service. SMOU uses -1 when nothing is owed."""

    amount: float | None = None
    ticket_id: int | None = None
    ticket_list: list[int] = []
    reason: str | None = None


class PaymentStatus(AppModel):
    unpaids: bool
    apparkb: Unpaid | None = Field(default=None, validation_alias="apparkB")
    agilpark: Unpaid | None = Field(default=None, validation_alias="agilPark")
    endolla: Unpaid | None = None
    residents: Unpaid | None = None
    taxi: Unpaid | None = None


class TicketService(AppModel):
    service_id: int
    name: str | None = None


class TicketKind(AppModel):
    id: int = Field(validation_alias=AliasChoices("ticketTypeId", "ticketStatusId"))
    description: str | None = None


class Ticket(AppModel):
    """A charge from any SMOU service. For Bicing, ``ref_code`` is the trip's ID."""

    id: int = Field(validation_alias="ticketId")
    ref_code: str | None = None
    service: TicketService | None = None
    type: TicketKind | None = Field(default=None, validation_alias="ticketType")
    status: TicketKind | None = Field(default=None, validation_alias="ticketStatus")
    amount: float | None = None
    start_date: UTCDatetime | None = None
    stop_date: UTCDatetime | None = None
    location: str | None = None
    plate_number: str | None = None


class PaymentCard(AppModel):
    """A saved payment card. SMOU hides most of its number."""

    id: int = Field(validation_alias="creditCardId")
    number: str | None = Field(default=None, validation_alias="creditNumber")
    expiration_date: UTCDatetime | None = None
    provider: str | None = None
    default: bool | None = None


class SubscribedPlan(AppModel):
    subscription_id: int
    subscription_name: str | None = None
    plan_id: int | None = None


class PaidSubscription(AppModel):
    """A subscription to any SMOU service, with what it cost."""

    service_id: int
    start_date: AwareDatetime | None = None
    end_date: AwareDatetime | None = None
    amount: float | None = None
    bicing: SubscribedPlan | None = None
    endolla: Any = None


class ChargingPlan(AppModel):
    """A plan of Endolla, the city's car chargers."""

    item_no: str
    item_name: str | None = None
    item_description: str | None = None
    unit_price: float | None = None
    prices: list[Any] = []
    discount_percentage: float | None = None
    discount_description: str | None = None
    id_group_customer_price: str | None = None
