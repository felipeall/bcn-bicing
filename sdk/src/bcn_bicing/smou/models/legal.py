"""SMOU's policies, terms and consents."""

from pydantic import AliasChoices, AwareDatetime, Field

from ..._model import CamelModel


class PolicyType(CamelModel):
    privacy_policy_type: int
    description: str | None = None
    level: int | None = None


class PrivacyPolicy(CamelModel):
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


class ServiceCondition(CamelModel):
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


class Consent(CamelModel):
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


class Legal(CamelModel):
    """What an account has accepted."""

    privacy_policies: list[PrivacyPolicy] = []
    service_conditions: list[ServiceCondition] = []
    consents: list[Consent] = []
    user_must_review: bool | None = None
