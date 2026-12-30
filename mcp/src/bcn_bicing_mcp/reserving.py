"""The only tool that changes anything.

A reservation cannot be cancelled, and an unused one is a strike. So the person confirms each one
in the assistant's app, it is sent once, and it is never repeated after a doubtful answer.
"""

import asyncio
from collections.abc import Callable
from typing import Annotated, Literal

from mcp.server import MCPServer
from mcp.server.elicitation import AcceptedElicitation, DeclinedElicitation, ElicitationResult
from mcp.server.mcpserver.exceptions import ToolError
from mcp.server.mcpserver.resolve import Elicit, Resolve
from mcp_types import ToolAnnotations
from pydantic import BaseModel, Field

from bcn_bicing import AsyncBicingClient, BicingError, bicing

from .accounts import Accounts
from .failures import explained
from .models import Reservation, ReservationResult

StationId = Annotated[
    str, Field(pattern=r"^[0-9]+$", description="The station's id from nearest_stations")
]
BikeType = Literal["mechanical", "ebike"]

_BIKES = {
    "mechanical": (bicing.BikeType.MECHANICAL, "a mechanical bike"),
    "ebike": (bicing.BikeType.EBIKE, "an electric bike"),
}


class Confirmation(BaseModel):
    """Accepting is the whole answer, so there is nothing to fill in."""


def add_reserve_bike(server: MCPServer, accounts: Accounts, person: Callable[[], str]) -> None:
    async def ask(station_id: StationId, bike_type: BikeType) -> Elicit[Confirmation]:
        # With new versions of MCP, this runs again once the person has answered. The question must
        # then be the same, so it has nothing in it that changes by itself.
        async with explained(), accounts.client(person()) as client:
            profile, current, stations = await asyncio.gather(
                client.bicing.profile(),
                client.bicing.reservations(),
                client.gbfs.v3.station_information(),
            )
        if current:
            raise ToolError("There is a reservation already, so nothing was reserved.")
        if profile.can_reserve is False:
            raise ToolError("Bicing says that this account cannot reserve now.")
        name = next((s.name[0].text for s in stations if s.station_id == station_id), None)
        if name is None:
            raise ToolError("There is no station with this ID, so nothing was reserved.")
        return Elicit(
            f"Reserve {_BIKES[bike_type][1]} at {name} (station {station_id})?\n\n"
            "It is held for about 5 minutes and cannot be cancelled. "
            "If you do not use it in time, Bicing counts a strike.",
            Confirmation,
        )

    @server.tool(
        annotations=ToolAnnotations(
            read_only_hint=False, destructive_hint=True, idempotent_hint=False, open_world_hint=True
        )
    )
    async def reserve_bike(
        station_id: StationId,
        bike_type: BikeType,
        answer: Annotated[ElicitationResult[Confirmation], Resolve(ask)],
    ) -> ReservationResult:
        """Reserve a bike at a station, after the user confirms it in their app.

        Use it only when the user asks for a reservation. It cannot be cancelled, and an unused one
        counts as a strike. Never call it again after an unclear outcome unless the user asks.
        """
        if isinstance(answer, DeclinedElicitation):
            return ReservationResult(
                outcome="declined",
                what_to_do="The user said no, so nothing was reserved. Do not ask again.",
            )
        if not isinstance(answer, AcceptedElicitation):
            return ReservationResult(
                outcome="closed",
                what_to_do="The confirmation was closed without an answer, so nothing was "
                "reserved. Ask the user whether they still want the bike.",
            )
        async with explained(), accounts.client(person()) as client:
            try:
                sent = await client.bicing.reserve(station_id, _BIKES[bike_type][0])
            except BicingError:
                # The bike may be held all the same: only the answer is known to be missing.
                return await _unclear(client)
            reservation = Reservation.model_validate(sent)
            if reservation.accepted is None:
                return await _unclear(client, reservation)
        if reservation.accepted:
            what_to_do = "Tell the user how long they have, from seconds_left."
            if reservation.station_id not in (station_id, None):
                what_to_do = (
                    f"Warn the user: they asked for station {station_id}, but Bicing answered with "
                    f"station {reservation.station_id}. They must check the SMOU app at once. "
                    "Do not reserve again."
                )
            return ReservationResult(
                outcome="reserved",
                what_to_do=what_to_do,
                reservation=reservation,
            )
        return ReservationResult(
            outcome="refused",
            what_to_do="Bicing refused, so nothing is reserved. Ask the user what to do.",
            reservation=reservation,
        )


async def _unclear(
    client: AsyncBicingClient, reservation: Reservation | None = None
) -> ReservationResult:
    try:
        found = await client.bicing.reservations()
    except BicingError:
        current = None
    else:
        current = [Reservation.model_validate(r) for r in found]
    return ReservationResult(
        outcome="unclear",
        what_to_do="A bike may be reserved. Do not try again. Tell the user what current shows, "
        "and to check the SMOU app.",
        reservation=reservation,
        current=current,
    )
