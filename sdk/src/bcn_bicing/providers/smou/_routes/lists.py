"""SMOU's settings and lists."""

from typing import Any

from ...._core.credentials import Needs
from ...._core.request import Request
from ..models import (
    AppSettings,
    CardStatus,
    City,
    Country,
    ElectricGroup,
    Service,
    Setting,
    TicketType,
    ZoneType,
)
from ._base import V5


def app_settings() -> Request[AppSettings]:
    return Request(V5 + "/appInit", AppSettings)


def web_settings() -> Request[list[Setting]]:
    return Request(V5 + "/webInit", list[Setting])


def cities() -> Request[list[City]]:
    return Request(V5 + "/cities", list[City])


def countries() -> Request[list[Country]]:
    return Request(V5 + "/countries", list[Country])


def services() -> Request[list[Service]]:
    return Request(V5 + "/services", list[Service])


def zone_types() -> Request[list[ZoneType]]:
    return Request(V5 + "/zoneTypes", list[ZoneType])


def all_cities() -> Request[list[City]]:
    return Request(V5 + "/cities/all", list[City], Needs.SIGN_IN)


def electric_groups() -> Request[list[ElectricGroup]]:
    return Request(V5 + "/electricGroups", list[ElectricGroup], Needs.SIGN_IN)


def card_statuses() -> Request[list[CardStatus]]:
    return Request(V5 + "/creditcardStatus", list[CardStatus], Needs.SIGN_IN)


def ticket_types() -> Request[list[TicketType]]:
    return Request(V5 + "/ticketTypes", list[TicketType], Needs.SIGN_IN)


def incident_subjects() -> Request[list[dict[str, Any]]]:
    # Always empty when we looked, so we do not know its fields.
    return Request(V5 + "/incidences/subjects", list[dict[str, Any]], Needs.SIGN_IN)
