"""SMOU's policies, terms and consents."""

from ..._http import Needs, Request, parser
from ...session import Session
from ..models import Legal, PrivacyPolicy, ServiceCondition
from ._common import V5_URL, ServiceQuery, fixed, of_user

privacy_policies = fixed(
    "/v5/privacyPolicies", list[PrivacyPolicy], "SMOU's privacy policies", Needs.NOTHING
)
service_conditions = fixed(
    "/v5/serviceConditions", list[ServiceCondition], "SMOU's service conditions", Needs.NOTHING
)
legal = of_user("/legal", Legal, "SMOU's accepted terms")
bsm_legal = of_user("/legal/bsm", Legal, "SMOU's accepted terms")


_parse_condition = parser(ServiceCondition, "SMOU's service condition")


def accepted_condition(session: Session, service_id: int) -> Request[ServiceCondition]:
    path = f"serviceConditions/service/{ServiceQuery(service_id=service_id).service_id}"
    return Request(
        f"{V5_URL}/users/{session.user_id}/{path}",
        _parse_condition,
        needs=Needs.SIGN_IN,
        label=f"{V5_URL}/users/{{id}}/{path}",
    )
