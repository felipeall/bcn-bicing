"""What Bicing's account routes return. Field names are ours; the aliases are Bicing's.

A field is required only if the record would mean nothing without it. The rest may be None,
because these routes are undocumented and accounts differ.
"""

from .account import Key, Profile, Subscription
from .reservations import Reservation
from .trips import Trip, TripBike, UnlockResult

__all__ = ["Key", "Profile", "Reservation", "Subscription", "Trip", "TripBike", "UnlockResult"]
