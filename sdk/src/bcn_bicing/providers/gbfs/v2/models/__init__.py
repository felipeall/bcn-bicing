"""What GBFS 2.3 returns, in its own shape. Each request is for one language."""

from .stations import StationInformation, StationStatus, VehicleType
from .system import PricingPlan, SystemInformation, VehicleTotals

__all__ = [
    "PricingPlan",
    "StationInformation",
    "StationStatus",
    "SystemInformation",
    "VehicleTotals",
    "VehicleType",
]
