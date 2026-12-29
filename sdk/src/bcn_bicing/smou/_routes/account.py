"""What SMOU knows about an account, and its Bicing keys, plans and totals."""

from typing import Any, Literal

from pydantic import BaseModel

from ..._http import Needs, Request, parser
from ...bicing.models import Key, Subscription
from ..models import (
    BicingLink,
    Bookmark,
    ChargingPlan,
    PaidSubscription,
    PaymentCard,
    PaymentStatus,
    PrivateVehicle,
    RideStats,
    Service,
    ServicesStatus,
    ServiceStatus,
    Ticket,
    User,
)
from ._common import BASE_URL, V5_URL, ServiceQuery, fixed, of_user

services_status = fixed(
    "/v5/services/all/status", ServicesStatus, "SMOU's service status", Needs.SIGN_IN
)
tickets = fixed("/v5/tickets", list[Ticket], "SMOU's tickets", Needs.SIGN_IN)
vehicles = fixed("/v5/vehicles", list[PrivateVehicle], "SMOU's vehicles", Needs.SIGN_IN)
payment_cards = fixed(
    "/payments-api/creditcards", list[PaymentCard], "SMOU's payment cards", Needs.SIGN_IN
)
bookmarks = fixed("/bookmarks-api/bookmarks", list[Bookmark], "SMOU's bookmarks", Needs.SIGN_IN)
charging_plans = fixed(
    "/v5/services/endolla/subscriptions", list[ChargingPlan], "SMOU's charging plans", Needs.SIGN_IN
)

# Always empty when we looked, so we do not know their fields.
Unknown = dict[str, Any]
movements = fixed("/v5/movements", list[Unknown], "SMOU's movements", Needs.SIGN_IN)
vehicle_cards = fixed("/v5/veCards", list[Unknown], "SMOU's vehicle cards", Needs.SIGN_IN)

# Bicing's answers, passed on by SMOU. Unlike Bicing, it needs no API key for them.
keys = fixed("/v5/pbscproxy/keys", list[Key], "the Bicing keys", Needs.SIGN_IN)
subscriptions = fixed(
    "/v5/pbscproxy/subscriptions", list[Subscription], "the Bicing subscriptions", Needs.SIGN_IN
)
ride_stats = fixed("/v5/pbscproxy/stats", RideStats, "the Bicing ride statistics", Needs.SIGN_IN)

type ServiceName = Literal["agilpark", "apparkb", "endolla"]


class _ServicePath(BaseModel):
    name: Literal["agilpark", "apparkb", "endolla"]


user = of_user("", User, "SMOU's user")
payment_status = of_user("/paymentStatus", PaymentStatus, "SMOU's payment status")
active_services = of_user("/services", list[Service], "SMOU's active services")
bicing_link = of_user("", BicingLink, "SMOU's Bicing link", f"{BASE_URL}/bicing-api/bicing/info")

_parse_service_status = parser(ServiceStatus, "SMOU's service status")
_parse_paid = parser(list[PaidSubscription], "SMOU's paid subscriptions")


def service_status(service: ServiceName) -> Request[ServiceStatus]:
    name = _ServicePath(name=service).name
    path = "agilPark" if name == "agilpark" else name
    url = f"{V5_URL}/services/{path}/status"
    return Request(url, _parse_service_status, needs=Needs.SIGN_IN)


def paid_subscriptions(service_id: int) -> Request[list[PaidSubscription]]:
    query = ServiceQuery(service_id=service_id)
    return Request(
        f"{V5_URL}/subscriptions",
        _parse_paid,
        needs=Needs.SIGN_IN,
        params={"serviceId": query.service_id},
    )
