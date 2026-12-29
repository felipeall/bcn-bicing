"""SMOU's settings and lists."""

from typing import Any

from ..._http import Needs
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
from ._common import fixed

app_settings = fixed("/v5/appInit", AppSettings, "SMOU's app settings", Needs.NOTHING)
web_settings = fixed("/v5/webInit", list[Setting], "SMOU's web settings", Needs.NOTHING)
cities = fixed("/v5/cities", list[City], "SMOU's cities", Needs.NOTHING)
countries = fixed("/v5/countries", list[Country], "SMOU's countries", Needs.NOTHING)
services = fixed("/v5/services", list[Service], "SMOU's services", Needs.NOTHING)
zone_types = fixed("/v5/zoneTypes", list[ZoneType], "SMOU's zone types", Needs.NOTHING)

# These need an account all the same.
all_cities = fixed("/v5/cities/all", list[City], "SMOU's full city list", Needs.SIGN_IN)
electric_groups = fixed(
    "/v5/electricGroups", list[ElectricGroup], "SMOU's electric groups", Needs.SIGN_IN
)
card_statuses = fixed("/v5/creditcardStatus", list[CardStatus], "SMOU's card states", Needs.SIGN_IN)
ticket_types = fixed("/v5/ticketTypes", list[TicketType], "SMOU's ticket types", Needs.SIGN_IN)

# Always empty when we looked, so we do not know their fields.
Unknown = dict[str, Any]
incident_subjects = fixed(
    "/v5/incidences/subjects", list[Unknown], "SMOU's incident subjects", Needs.SIGN_IN
)
