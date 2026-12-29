"""What SMOU's routes share."""

from collections.abc import Callable

from pydantic import BaseModel, NonNegativeInt

from ..._http import Needs, Request, parser
from ...session import Session

BASE_URL = "https://api.bsmsa.eu/ext/srvl/bsm/maas/app"
V5_URL = f"{BASE_URL}/v5"


def fixed[T](path: str, type_: type[T], source: str, needs: Needs) -> Callable[[], Request[T]]:
    """Describe a route whose address never changes."""
    read = parser(type_, source, personal=needs is not Needs.NOTHING)
    request = Request(f"{BASE_URL}{path}", read, needs=needs)
    return lambda: request


def of_user[T](
    path: str, type_: type[T], source: str, base: str = f"{V5_URL}/users"
) -> Callable[[Session], Request[T]]:
    """Describe a route whose address holds the user ID, which stays out of errors."""
    read = parser(type_, source)
    return lambda session: Request(
        f"{base}/{session.user_id}{path}",
        read,
        needs=Needs.SIGN_IN,
        label=f"{base}/{{id}}{path}",
    )


class ServiceQuery(BaseModel):
    service_id: NonNegativeInt
