"""What was charged, what is owed, and what was bought."""

from ....core.credentials import Needs
from ....core.request import Request
from ..inputs import ServiceId
from ..models import ChargingPlan, PaidSubscription, PaymentCard, PaymentStatus, Ticket
from .base import URL, V5


def payment_status() -> Request[PaymentStatus]:
    return Request(V5 + "/users/{user_id}/paymentStatus", PaymentStatus, Needs.SIGN_IN)


def tickets() -> Request[list[Ticket]]:
    return Request(V5 + "/tickets", list[Ticket], Needs.SIGN_IN)


def payment_cards() -> Request[list[PaymentCard]]:
    return Request(URL + "/payments-api/creditcards", list[PaymentCard], Needs.SIGN_IN)


def charging_plans() -> Request[list[ChargingPlan]]:
    return Request(V5 + "/services/endolla/subscriptions", list[ChargingPlan], Needs.SIGN_IN)


def paid_subscriptions(service_id: int) -> Request[list[PaidSubscription]]:
    params = {"serviceId": ServiceId(service_id=service_id).service_id}
    return Request(V5 + "/subscriptions", list[PaidSubscription], Needs.SIGN_IN, params=params)
