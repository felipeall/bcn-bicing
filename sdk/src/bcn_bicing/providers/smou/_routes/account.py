"""The SMOU account, and what is in use now."""

from typing import Any

from ...._core.credentials import Needs
from ...._core.request import Request
from .._inputs import ServiceName, ServicePath
from ..models import Bookmark, PrivateVehicle, Service, ServicesStatus, ServiceStatus, User
from ._base import URL, V5


def user() -> Request[User]:
    return Request(V5 + "/users/{user_id}", User, Needs.SIGN_IN)


def active_services() -> Request[list[Service]]:
    return Request(V5 + "/users/{user_id}/services", list[Service], Needs.SIGN_IN)


def services_status() -> Request[ServicesStatus]:
    return Request(V5 + "/services/all/status", ServicesStatus, Needs.SIGN_IN)


def service_status(service: ServiceName) -> Request[ServiceStatus]:
    name = ServicePath(service=service).service
    # The only one that SMOU writes with a capital letter.
    path = {"service": "agilPark" if name == "agilpark" else name}
    return Request(V5 + "/services/{service}/status", ServiceStatus, Needs.SIGN_IN, path=path)


def vehicles() -> Request[list[PrivateVehicle]]:
    return Request(V5 + "/vehicles", list[PrivateVehicle], Needs.SIGN_IN)


def bookmarks() -> Request[list[Bookmark]]:
    return Request(URL + "/bookmarks-api/bookmarks", list[Bookmark], Needs.SIGN_IN)


# The next two were always empty when we looked, so we do not know their fields.


def movements() -> Request[list[dict[str, Any]]]:
    return Request(V5 + "/movements", list[dict[str, Any]], Needs.SIGN_IN)


def vehicle_cards() -> Request[list[dict[str, Any]]]:
    return Request(V5 + "/veCards", list[dict[str, Any]], Needs.SIGN_IN)
