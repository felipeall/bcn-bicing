"""SMOU's settings, lists and legal texts. Account models are in ``bcn_bicing`` itself."""

from typing import Any

from pydantic import AliasChoices, AwareDatetime, ConfigDict, Field
from pydantic.alias_generators import to_camel

from ._model import SourceModel


class _Smou(SourceModel):
    model_config = ConfigDict(alias_generator=to_camel)


class Translations(_Smou):
    es: str | None = None
    ca: str | None = Field(default=None, validation_alias=AliasChoices("ca", "cat"))
    en: str | None = None


class Setting(_Smou):
    """One of SMOU's settings. ``value`` is always text: ``value_type`` says how to read it."""

    configuration_id: str
    description: str | None = None
    value_type: str | None = None
    unit: str | None = None
    value: str | None = None
    family: str | None = None


class AppSettings(_Smou):
    ads: list[Any] = []
    system_configs: list[Setting]


class City(_Smou):
    juridic_id: int
    name: str
    nif: str | None = None
    crm_code: str | None = None
    is_visible: bool | None = None


class Country(_Smou):
    iso: str
    country: str


class Service(_Smou):
    service_id: int
    name: str
    description: str | None = None
    status: str | None = None
    mandatory: list[str] = []
    order: int | None = None
    family: str | None = None
    extra_info: Any = None
    activation_date: Any = None


class ZoneType(_Smou):
    zone_type_id: int
    name: str
    rgb: str | None = None
    description: Translations | None = None


class PolicyType(_Smou):
    privacy_policy_type: int
    description: str | None = None
    level: int | None = None


class PrivacyPolicy(_Smou):
    privacy_policies_id: int
    version: int | None = None
    active: bool | None = None
    publish_date: AwareDatetime | None = None
    url: str | None = None
    url_ca: str | None = Field(default=None, validation_alias=AliasChoices("url_ca", "urlCa"))
    url_es: str | None = Field(default=None, validation_alias=AliasChoices("url_es", "urlEs"))
    url_en: str | None = Field(default=None, validation_alias=AliasChoices("url_en", "urlEn"))
    type: PolicyType | None = None
    accepted: bool | None = None


class ServiceCondition(_Smou):
    """``accepted`` is only set in answers about an account."""

    service_condition_id: int
    service_id: int | None = None
    version: int | None = None
    active: bool | None = Field(
        default=None, validation_alias=AliasChoices("active", "isActiveService")
    )
    publish_date: AwareDatetime | None = None
    url: str | None = None
    url_ca: str | None = Field(default=None, validation_alias=AliasChoices("url_ca", "urlCa"))
    url_es: str | None = Field(default=None, validation_alias=AliasChoices("url_es", "urlEs"))
    url_en: str | None = Field(default=None, validation_alias=AliasChoices("url_en", "urlEn"))
    accepted: bool | None = None


class Consent(_Smou):
    consent_id: int
    internal_name: str | None = None
    visible: bool | None = None
    accepted: bool | None = None
    accepted_at: AwareDatetime | None = None
    rejected_at: AwareDatetime | None = None
    publish_date: AwareDatetime | None = None
    text_ca: str | None = None
    text_es: str | None = None
    text_en: str | None = None
    url: str | None = None


class Legal(_Smou):
    """What an account has accepted."""

    privacy_policies: list[PrivacyPolicy] = []
    service_conditions: list[ServiceCondition] = []
    consents: list[Consent] = []
    user_must_review: bool | None = None


class ElectricGroup(_Smou):
    grouping_id: int
    grouping_name: Translations | None = None
    description: str | None = None
    is_app: bool | None = None
    default_state_map: bool | None = None
    selectable: bool | None = None
    charge_in_map: bool | None = None


class CardStatus(_Smou):
    status_id: int
    description: str | None = None


class TicketType(_Smou):
    ticket_type_id: int
    description: str | None = None


class BicingLink(_Smou):
    """How a SMOU account is linked to its Bicing account, whose ID is ``comet_id``."""

    user_id: int
    comet_id: int | None = None
    username: str | None = None
    comet_email: str | None = None
    vinculation_status: int | None = None
    status: str | None = None
    suspended: bool | None = None
    suspension_reason: str | None = None
    subscription_id: int | None = None
    plan_id: int | None = None
    plan_name: str | None = None
    start_time: AwareDatetime | None = None
    end_time: AwareDatetime | None = None
    auto_renew: bool | None = None
    virtual_key: str | None = None


class SubscribedPlan(_Smou):
    subscription_id: int
    subscription_name: str | None = None
    plan_id: int | None = None


class PaidSubscription(_Smou):
    """A subscription to any SMOU service, with what it cost."""

    service_id: int
    start_date: AwareDatetime | None = None
    end_date: AwareDatetime | None = None
    amount: float | None = None
    bicing: SubscribedPlan | None = None
    endolla: Any = None


class ChargingPlan(_Smou):
    """A plan of Endolla, the city's car chargers."""

    item_no: str
    item_name: str | None = None
    item_description: str | None = None
    unit_price: float | None = None
    prices: list[Any] = []
    discount_percentage: float | None = None
    discount_description: str | None = None
    id_group_customer_price: str | None = None
