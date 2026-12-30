"""The Bicing account, its cards and its plans."""

from ....core.credentials import Needs
from ....core.request import Request
from ..models import Key, Profile, Subscription
from .base import URL


def profile() -> Request[Profile]:
    return Request(URL + "/profile", Profile, Needs.API_KEY)


def keys() -> Request[list[Key]]:
    return Request(URL + "/profile/keys", list[Key], Needs.API_KEY)


def subscriptions() -> Request[list[Subscription]]:
    return Request(URL + "/profile/subscriptions", list[Subscription], Needs.API_KEY)
