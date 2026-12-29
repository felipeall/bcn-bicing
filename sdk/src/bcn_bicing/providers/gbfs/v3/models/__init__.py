"""What GBFS 3.0 returns, in its own shape. Text comes in every language at once."""

from .stations import StationInformation, StationStatus, Text, VehicleType
from .system import PricingPlan, SystemInformation

__all__ = [
    "PricingPlan",
    "StationInformation",
    "StationStatus",
    "SystemInformation",
    "Text",
    "VehicleType",
]
