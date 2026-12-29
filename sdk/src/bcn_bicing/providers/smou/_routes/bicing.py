"""What SMOU knows about Bicing. Unlike Bicing, it asks for no API key."""

from datetime import datetime

from ...._core.credentials import Needs
from ...._core.request import Request
from ...bicing.models import Key, Subscription
from .._answers import StationPredictions, one_per_value
from .._inputs import PredictionQuery
from ..models import BicingLink, Prediction, RideStats
from ._base import URL, V5


def keys() -> Request[list[Key]]:
    return Request(V5 + "/pbscproxy/keys", list[Key], Needs.SIGN_IN)


def subscriptions() -> Request[list[Subscription]]:
    return Request(V5 + "/pbscproxy/subscriptions", list[Subscription], Needs.SIGN_IN)


def ride_stats() -> Request[RideStats]:
    return Request(V5 + "/pbscproxy/stats", RideStats, Needs.SIGN_IN)


def bicing_link() -> Request[BicingLink]:
    return Request(URL + "/bicing-api/bicing/info/{user_id}", BicingLink, Needs.SIGN_IN)


def bike_probabilities(at: datetime) -> Request[list[Prediction]]:
    return _predictions("probability-predictions", at)


def predicted_bikes(at: datetime) -> Request[list[Prediction]]:
    return _predictions("occupation-predictions", at)


def _predictions(kind: str, at: datetime) -> Request[list[Prediction]]:
    return Request(
        URL + "/bicing-api/bicing-dispo/" + kind,
        list[StationPredictions],
        params=PredictionQuery(at=at).params(),
        inside=("data",),
    ).then(one_per_value)
