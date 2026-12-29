"""The Bicing account, its cards and its plans."""

from ...._core.credentials import Needs
from ...._core.request import Request
from ..models import Key, Profile, Subscription
from ._base import URL


def profile() -> Request[Profile]:
    return Request(URL + "/profile", Profile, Needs.API_KEY)


def keys() -> Request[list[Key]]:
    return Request(URL + "/profile/keys", list[Key], Needs.API_KEY)


def subscriptions() -> Request[list[Subscription]]:
    return Request(URL + "/profile/subscriptions", list[Subscription], Needs.API_KEY)
