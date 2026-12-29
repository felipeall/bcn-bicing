"""Bicing stations."""

from pydantic import AwareDatetime, Field

from ...._core.model import AppModel
from ._base import _Layer


class StationAvailability(AppModel):
    """``last_update`` is when SMOU updated the whole list, not when the station reported."""

    station_id: str
    obcn: str | None = None
    status: str | None = None
    bikes_available: int
    mechanical_bikes_available: int | None = None
    electric_bikes_available: int | None = None
    bikes_disabled: int | None = None
    docks_available: int
    docks_disabled: int | None = None
    last_update: AwareDatetime | None = None


class BicingStation(_Layer):
    """The meaning of the four ``pr_`` times is not documented."""

    obcn: str | None = Field(default=None, validation_alias="OBCN")
    address: str | None = Field(default=None, validation_alias="ADDRESS")
    altitude: float | None = Field(default=None, validation_alias="ALTITUDE")
    status: str | None = Field(default=None, validation_alias="STATUS")
    mechanical_bikes_available: int | None = Field(default=None, validation_alias="NUM_AV_M")
    electric_bikes_available: int | None = Field(default=None, validation_alias="NUM_AV_E")
    bikes_disabled: int | None = Field(default=None, validation_alias="NUM_DIS")
    docks_disabled: int | None = Field(default=None, validation_alias="DOCKS_DIS")
    pr_dock_start: str | None = Field(default=None, validation_alias="PR_DOCK_START")
    pr_dock_end: str | None = Field(default=None, validation_alias="PR_DOCK_END")
    pr_undo_start: str | None = Field(default=None, validation_alias="PR_UNDO_START")
    pr_undo_end: str | None = Field(default=None, validation_alias="PR_UNDO_END")
