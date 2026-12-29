"""SMOU's settings and lists."""

from typing import Any

from pydantic import AliasChoices, Field

from ...._core.model import AppModel


class Translations(AppModel):
    es: str | None = None
    ca: str | None = Field(default=None, validation_alias=AliasChoices("ca", "cat"))
    en: str | None = None


class Setting(AppModel):
    """One of SMOU's settings. ``value`` is always text: ``value_type`` says how to read it."""

    configuration_id: str
    description: str | None = None
    value_type: str | None = None
    unit: str | None = None
    value: str | None = None
    family: str | None = None


class AppSettings(AppModel):
    ads: list[Any] = []
    system_configs: list[Setting]


class City(AppModel):
    juridic_id: int
    name: str
    nif: str | None = None
    crm_code: str | None = None
    is_visible: bool | None = None


class Country(AppModel):
    iso: str
    country: str


class Service(AppModel):
    service_id: int
    name: str
    description: str | None = None
    status: str | None = None
    mandatory: list[str] = []
    order: int | None = None
    family: str | None = None
    extra_info: Any = None
    activation_date: Any = None


class ZoneType(AppModel):
    zone_type_id: int
    name: str
    rgb: str | None = None
    description: Translations | None = None


class ElectricGroup(AppModel):
    grouping_id: int
    grouping_name: Translations | None = None
    description: str | None = None
    is_app: bool | None = None
    default_state_map: bool | None = None
    selectable: bool | None = None
    charge_in_map: bool | None = None


class CardStatus(AppModel):
    status_id: int
    description: str | None = None


class TicketType(AppModel):
    ticket_type_id: int
    description: str | None = None
