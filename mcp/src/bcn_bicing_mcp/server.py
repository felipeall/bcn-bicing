"""The tools that an assistant can use."""

import asyncio
import logging
import os
from collections.abc import Awaitable, Callable
from datetime import UTC, datetime
from typing import Annotated, Literal

from fastmcp import FastMCP
from fastmcp.server.auth import AuthProvider
from mcp.server.request_state import RequestStateSecurity
from mcp.types import ToolAnnotations
from pydantic import Field

from bcn_bicing import AsyncBicingClient, bicing, build_stations, find_nearest

from .accounts import Accounts
from .failures import explained
from .models import (
    AccountStatus,
    NearestStations,
    PageResult,
    Reservation,
    Reservations,
    RideStats,
    Trip,
    Trips,
)
from .reserving import CONFIRMATION_SECONDS, MakeLink, add_reserve_bike, add_reserve_bike_at_once

INSTRUCTIONS = """\
Live data from Barcelona's Bicing, and the user's own account. It is unofficial.
Counts are what Bicing reports: check is_renting, is_returning and last_reported before relying \
on them. Times are in UTC."""

_reads = ToolAnnotations(read_only_hint=True, open_world_hint=True)


def create_server(
    accounts: Accounts,
    *,
    person: Callable[[], str],
    account_tools: bool = True,
    confirm_reservations: bool = True,
    auth: AuthProvider | None = None,
    confirmation_key: bytes | None = None,
    make_link: MakeLink | None = None,
    wait: Callable[[str, str], Awaitable[PageResult]] | None = None,
) -> FastMCP:
    """``person`` returns the ID of whoever is calling, and raises if they may not use this.

    Copies of a server need the same ``confirmation_key``, because another copy may get the answer.
    ``make_link`` is for apps that cannot ask the person. Without it, they cannot reserve.
    ``wait`` returns what a person did on one of the server's pages.
    """
    server = FastMCP(
        "bcn-bicing",
        instructions=INSTRUCTIONS,
        auth=auth,
        # An unexpected error may have private data in it.
        mask_error_details=True,
        request_state_security=RequestStateSecurity(
            keys=[confirmation_key or os.urandom(32)], ttl=CONFIRMATION_SECONDS
        ),
    )
    # At INFO, httpx writes every address, with the user's and trips' IDs in it.
    logging.getLogger("httpx").setLevel(logging.WARNING)

    @server.tool(annotations=_reads)
    async def nearest_stations(
        lat: Annotated[float, Field(ge=-90, le=90, description="Latitude, in degrees")],
        lon: Annotated[float, Field(ge=-180, le=180, description="Longitude, in degrees")],
        k: Annotated[int, Field(ge=1, le=50, description="How many stations to return")] = 5,
        status: Annotated[
            Literal["all", "in_service"],
            Field(description="in_service: only stations installed, renting and taking returns"),
        ] = "all",
    ) -> NearestStations:
        """Find the Bicing stations closest to a location, with their bikes and docks right now.

        Distances are in a straight line. The closest can be empty: ask for more to find one with
        the bikes or docks that are needed.
        """
        person()
        async with explained(), AsyncBicingClient() as client:
            feeds = client.gbfs.v3
            fetched_at = datetime.now(UTC)
            stations = build_stations(
                *await asyncio.gather(
                    feeds.station_information(), feeds.station_status(), feeds.vehicle_types()
                )
            )
        return NearestStations(
            fetched_at=fetched_at,
            stations=find_nearest(
                stations, lat=lat, lon=lon, k=k, in_service=status == "in_service"
            ),
        )

    if not account_tools:
        return server

    @server.tool(annotations=_reads)
    async def ride_stats() -> RideStats:
        """Get the user's Bicing ride totals."""
        async with explained(), accounts.client(person(), needs_api_key=False) as client:
            return RideStats.model_validate(await client.smou.ride_stats())

    @server.tool(annotations=_reads)
    async def account_status() -> AccountStatus:
        """Get the user's Bicing plan, and whether they can rent and reserve now."""
        async with explained(), accounts.client(person()) as client:
            return AccountStatus.model_validate(await client.bicing.profile())

    @server.tool(annotations=_reads)
    async def trips(
        period: bicing.TripPeriod = "all",
        page: Annotated[int, Field(ge=1, description="Up to 50 trips each")] = 1,
    ) -> Trips:
        """List the user's Bicing trips.

        Page 1 has the newest trips, but each page lists its own oldest first. A page past the end
        is empty.
        """
        async with explained(), accounts.client(person()) as client:
            found = await client.bicing.trips(period=period, page=page)
            return Trips(trips=[Trip.model_validate(trip) for trip in found])

    @server.tool(annotations=_reads)
    async def open_trips() -> Trips:
        """List the user's rides in progress. One that began last month may be missing."""
        async with explained(), accounts.client(person()) as client:
            found = await client.bicing.open_trips()
            return Trips(trips=[Trip.model_validate(trip) for trip in found])

    @server.tool(annotations=_reads)
    async def reservations() -> Reservations:
        """List the user's current Bicing reservations."""
        async with explained(), accounts.client(person()) as client:
            found = await client.bicing.reservations()
            return Reservations(reservations=[Reservation.model_validate(r) for r in found])

    if confirm_reservations:
        add_reserve_bike(server, accounts, person, make_link)
    else:
        add_reserve_bike_at_once(server, accounts, person)

    if wait is None:
        return server

    @server.tool(annotations=_reads)
    async def wait_for_page(
        page_id: Annotated[
            str, Field(pattern=r"^[A-Za-z0-9_-]{1,64}$", description="It comes with the link")
        ],
    ) -> PageResult:
        """Wait for the user on a page of this server, and learn what they did there.

        Call it right after giving them any link from this server. It returns once they finish or
        leave. After about 25 seconds it says waiting: then call it again.
        """
        async with explained():
            return await wait(person(), page_id)

    return server
