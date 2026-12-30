"""What the helpers build, in a shape of ours."""

from pydantic import AwareDatetime, BaseModel, ConfigDict


class _Model(BaseModel):
    model_config = ConfigDict(frozen=True)


class Area(_Model):
    """A district or neighbourhood."""

    code: str
    name: str


class Bikes(_Model):
    """Bike counts as Bicing reports them.

    ``mechanical`` and ``ebike`` may not add up to ``available``.
    """

    available: int
    mechanical: int
    ebike: int
    disabled: int | None


class Docks(_Model):
    available: int
    disabled: int | None


class Station(_Model):
    """A Bicing station and what is available at it.

    Counts alone do not mean a station is usable: check ``is_installed``, ``is_renting``,
    ``is_returning`` and ``last_reported`` too.
    """

    id: str
    city_station_number: str | None
    name: str
    address: str | None
    post_code: str | None
    district: Area | None
    neighbourhood: Area | None
    lat: float
    lon: float
    capacity: int | None
    is_installed: bool
    is_renting: bool
    is_returning: bool
    bikes: Bikes
    docks: Docks
    last_reported: AwareDatetime


class NearestStation(_Model):
    distance_m: int
    station: Station
