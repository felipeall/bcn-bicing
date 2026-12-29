"""SMOU's policies, terms and consents."""

from ...._core.credentials import Needs
from ...._core.request import Request
from .._inputs import ServiceId
from ..models import Legal, PrivacyPolicy, ServiceCondition
from ._base import V5


def privacy_policies() -> Request[list[PrivacyPolicy]]:
    return Request(V5 + "/privacyPolicies", list[PrivacyPolicy])


def service_conditions() -> Request[list[ServiceCondition]]:
    return Request(V5 + "/serviceConditions", list[ServiceCondition])


def legal() -> Request[Legal]:
    return Request(V5 + "/users/{user_id}/legal", Legal, Needs.SIGN_IN)


def bsm_legal() -> Request[Legal]:
    return Request(V5 + "/users/{user_id}/legal/bsm", Legal, Needs.SIGN_IN)


def accepted_condition(service_id: int) -> Request[ServiceCondition]:
    return Request(
        V5 + "/users/{user_id}/serviceConditions/service/{service_id}",
        ServiceCondition,
        Needs.SIGN_IN,
        path=ServiceId(service_id=service_id).model_dump(),
    )
