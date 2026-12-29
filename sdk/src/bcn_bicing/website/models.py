"""What Bicing's website returns, in its own shape."""

from pydantic import Field

from .._core.model import SourceModel


class Station(SourceModel):
    """``status``, ``type_bicing`` and ``disponibilidad`` are codes the website does not explain."""

    id: str
    obcn: str | None = None
    lat: float = Field(validation_alias="latitude")
    lon: float = Field(validation_alias="longitude")
    street_name: str | None = Field(default=None, validation_alias="streetName")
    street_number: str | None = Field(default=None, validation_alias="streetNumber")
    bikes: int
    mechanical_bikes: int | None = None
    electrical_bikes: int | None = None
    slots: int
    status: int | None = None
    type: str | None = None
    type_bicing: int | None = None
    disponibilidad: int | None = None
    icon: str | None = None
    transition_start: str | None = None
    transition_end: str | None = None
