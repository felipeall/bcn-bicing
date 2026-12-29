"""The asyncio version of ``_sections``: the same sections, with the same methods."""

from datetime import datetime
from typing import Any

from . import gbfs_v1, gbfs_v2, gbfs_v3, maps, smou, website
from ._http import AsyncHttp
from ._routes import bicing as _bicing_routes
from ._routes import gbfs as _gbfs_routes
from ._routes import maps as _maps_routes
from ._routes import smou as _smou_routes
from ._routes import website as _website_routes
from ._routes.gbfs import Language
from ._routes.smou import ServiceName
from .account import (
    BikeType,
    Bookmark,
    Key,
    PaymentCard,
    PaymentStatus,
    PrivateVehicle,
    Profile,
    Reservation,
    RideStats,
    ServicesStatus,
    ServiceStatus,
    Subscription,
    Ticket,
    Trip,
    TripPeriod,
    UnlockResult,
    User,
)
from .models import Prediction


class _Section:
    def __init__(self, http: AsyncHttp) -> None:
        self._http = http


class AsyncGbfsV3(_Section):
    """GBFS 3.0, the newest version. Text comes in every language at once."""

    async def feeds(self) -> list[gbfs_v3.FeedLink]:
        """Return the feeds this version offers.

        **Needs:** nothing.
        """
        return await self._http.send(_gbfs_routes.V3_FEEDS)

    async def versions(self) -> list[gbfs_v3.Version]:
        """Return the GBFS versions that Bicing offers.

        **Needs:** nothing.
        """
        return await self._http.send(_gbfs_routes.V3_VERSIONS)

    async def station_information(self) -> list[gbfs_v3.StationInformation]:
        """Return where every station is.

        **Needs:** nothing.
        """
        return await self._http.send(_gbfs_routes.V3_STATION_INFORMATION)

    async def station_status(self) -> list[gbfs_v3.StationStatus]:
        """Return what is at every station now.

        **Needs:** nothing.
        """
        return await self._http.send(_gbfs_routes.V3_STATION_STATUS)

    async def vehicle_types(self) -> list[gbfs_v3.VehicleType]:
        """Return the types of bike.

        **Needs:** nothing.
        """
        return await self._http.send(_gbfs_routes.V3_VEHICLE_TYPES)

    async def system_information(self) -> gbfs_v3.SystemInformation:
        """Return facts about Bicing itself.

        **Needs:** nothing.
        """
        return await self._http.send(_gbfs_routes.V3_SYSTEM_INFORMATION)

    async def pricing_plans(self) -> list[gbfs_v3.PricingPlan]:
        """Return what each plan costs.

        **Needs:** nothing.
        """
        return await self._http.send(_gbfs_routes.V3_PRICING_PLANS)

    async def regions(self) -> list[dict[str, Any]]:
        """Return the regions. Always empty when we looked.

        **Needs:** nothing.
        """
        return await self._http.send(_gbfs_routes.V3_REGIONS)

    async def geofencing_zones(self) -> dict[str, Any]:
        """Return the zones with special rules. Always empty when we looked.

        **Needs:** nothing.
        """
        return await self._http.send(_gbfs_routes.V3_GEOFENCING_ZONES)


class AsyncGbfsV2(_Section):
    """GBFS 2.3. It adds altitude and a status for each station."""

    async def feeds(self, *, language: Language = "en") -> list[gbfs_v2.FeedLink]:
        """Return the feeds this version offers.

        **Needs:** nothing.
        """
        return await self._http.send(_gbfs_routes.v2_feeds(language))

    async def versions(self) -> list[gbfs_v2.Version]:
        """Return the GBFS versions that Bicing offers.

        **Needs:** nothing.
        """
        return await self._http.send(_gbfs_routes.V2_VERSIONS)

    async def station_information(
        self, *, language: Language = "en"
    ) -> list[gbfs_v2.StationInformation]:
        """Return where every station is.

        **Needs:** nothing.
        """
        return await self._http.send(_gbfs_routes.v2_station_information(language))

    async def station_status(self, *, language: Language = "en") -> list[gbfs_v2.StationStatus]:
        """Return what is at every station now.

        **Needs:** nothing.
        """
        return await self._http.send(_gbfs_routes.v2_station_status(language))

    async def vehicle_types(self, *, language: Language = "en") -> list[gbfs_v2.VehicleType]:
        """Return the types of bike.

        **Needs:** nothing.
        """
        return await self._http.send(_gbfs_routes.v2_vehicle_types(language))

    async def system_information(self, *, language: Language = "en") -> gbfs_v2.SystemInformation:
        """Return facts about Bicing itself.

        **Needs:** nothing.
        """
        return await self._http.send(_gbfs_routes.v2_system_information(language))

    async def pricing_plans(self, *, language: Language = "en") -> list[gbfs_v2.PricingPlan]:
        """Return what each plan costs.

        **Needs:** nothing.
        """
        return await self._http.send(_gbfs_routes.v2_pricing_plans(language))

    async def regions(self, *, language: Language = "en") -> list[dict[str, Any]]:
        """Return the regions. Always empty when we looked.

        **Needs:** nothing.
        """
        return await self._http.send(_gbfs_routes.v2_regions(language))

    async def geofencing_zones(self, *, language: Language = "en") -> dict[str, Any]:
        """Return the zones with special rules. Always empty when we looked.

        **Needs:** nothing.
        """
        return await self._http.send(_gbfs_routes.v2_geofencing_zones(language))


class AsyncGbfsV1(_Section):
    """GBFS 1.1, the oldest version."""

    async def feeds(self, *, language: Language = "en") -> list[gbfs_v1.FeedLink]:
        """Return the feeds this version offers.

        **Needs:** nothing.
        """
        return await self._http.send(_gbfs_routes.v1_feeds(language))

    async def station_information(
        self, *, language: Language = "en"
    ) -> list[gbfs_v1.StationInformation]:
        """Return where every station is.

        **Needs:** nothing.
        """
        return await self._http.send(_gbfs_routes.v1_station_information(language))

    async def station_status(self, *, language: Language = "en") -> list[gbfs_v1.StationStatus]:
        """Return what is at every station now.

        **Needs:** nothing.
        """
        return await self._http.send(_gbfs_routes.v1_station_status(language))

    async def system_information(self, *, language: Language = "en") -> gbfs_v1.SystemInformation:
        """Return facts about Bicing itself.

        **Needs:** nothing.
        """
        return await self._http.send(_gbfs_routes.v1_system_information(language))

    async def pricing_plans(self, *, language: Language = "en") -> list[gbfs_v1.PricingPlan]:
        """Return what each plan costs.

        **Needs:** nothing.
        """
        return await self._http.send(_gbfs_routes.v1_pricing_plans(language))

    async def regions(self, *, language: Language = "en") -> list[dict[str, Any]]:
        """Return the regions. Always empty when we looked.

        **Needs:** nothing.
        """
        return await self._http.send(_gbfs_routes.v1_regions(language))


class AsyncGbfs:
    """Bicing's feeds in the open GBFS standard, in every version it offers."""

    def __init__(self, http: AsyncHttp) -> None:
        self.v3 = AsyncGbfsV3(http)
        self.v2 = AsyncGbfsV2(http)
        self.v1 = AsyncGbfsV1(http)


class AsyncWebsite(_Section):
    """Bicing's website."""

    async def stations(self) -> list[website.Station]:
        """Return every station, as the website's map shows it.

        **Needs:** nothing.
        """
        return await self._http.send(_website_routes.STATIONS)


class AsyncMaps(_Section):
    """The maps in the SMOU app."""

    async def station_availability(self) -> list[maps.StationAvailability]:
        """Return what is at every station now, as the app shows it.

        **Needs:** nothing.
        """
        return await self._http.send(_maps_routes.STATION_AVAILABILITY)

    async def bicing_stations(self) -> list[maps.BicingStation]:
        """Return every Bicing station, with its altitude and status.

        **Needs:** nothing.
        """
        return await self._http.send(_maps_routes.BICING_STATIONS)

    async def ambici_stations(self) -> list[maps.AmbiciStation]:
        """Return every station of AMBici, the metropolitan bikes.

        **Needs:** nothing.
        """
        return await self._http.send(_maps_routes.AMBICI_STATIONS)


class AsyncSmou(_Section):
    """SMOU, the city's mobility app that Bicing accounts belong to."""

    async def bike_probabilities(self, at: datetime) -> list[Prediction]:
        """Return the predicted chance, from 0 to 1, of finding a bike at each station.

        **Needs:** nothing.
        """
        return await self._http.send(_smou_routes.bike_probabilities(at))

    async def predicted_bikes(self, at: datetime) -> list[Prediction]:
        """Return the predicted number of bikes at each station.

        **Needs:** nothing.
        """
        return await self._http.send(_smou_routes.predicted_bikes(at))

    async def app_settings(self) -> smou.AppSettings:
        """Return the settings of the SMOU app.

        **Needs:** nothing.
        """
        return await self._http.send(_smou_routes.app_settings())

    async def web_settings(self) -> list[smou.Setting]:
        """Return the settings of SMOU's website.

        **Needs:** nothing.
        """
        return await self._http.send(_smou_routes.web_settings())

    async def cities(self) -> list[smou.City]:
        """Return the cities that SMOU shows.

        **Needs:** nothing.
        """
        return await self._http.send(_smou_routes.cities())

    async def countries(self) -> list[smou.Country]:
        """Return the countries that SMOU knows.

        **Needs:** nothing.
        """
        return await self._http.send(_smou_routes.countries())

    async def services(self) -> list[smou.Service]:
        """Return SMOU's services, such as Bicing and parking.

        **Needs:** nothing.
        """
        return await self._http.send(_smou_routes.services())

    async def zone_types(self) -> list[smou.ZoneType]:
        """Return the types of zone, such as parking zones.

        **Needs:** nothing.
        """
        return await self._http.send(_smou_routes.zone_types())

    async def privacy_policies(self) -> list[smou.PrivacyPolicy]:
        """Return SMOU's privacy policies.

        **Needs:** nothing.
        """
        return await self._http.send(_smou_routes.privacy_policies())

    async def service_conditions(self) -> list[smou.ServiceCondition]:
        """Return the terms of each service.

        **Needs:** nothing.
        """
        return await self._http.send(_smou_routes.service_conditions())

    async def all_cities(self) -> list[smou.City]:
        """Return every city, including those that SMOU does not show.

        **Needs:** sign-in.
        """
        return await self._http.send(_smou_routes.all_cities())

    async def electric_groups(self) -> list[smou.ElectricGroup]:
        """Return the groups of electric vehicle.

        **Needs:** sign-in.
        """
        return await self._http.send(_smou_routes.electric_groups())

    async def card_statuses(self) -> list[smou.CardStatus]:
        """Return the states that a payment card can have.

        **Needs:** sign-in.
        """
        return await self._http.send(_smou_routes.card_statuses())

    async def ticket_types(self) -> list[smou.TicketType]:
        """Return the types of ticket.

        **Needs:** sign-in.
        """
        return await self._http.send(_smou_routes.ticket_types())

    async def keys(self) -> list[Key]:
        """Return the account's Bicing cards and virtual keys.

        **Needs:** sign-in.
        """
        return await self._http.send(_smou_routes.keys())

    async def subscriptions(self) -> list[Subscription]:
        """Return current and past Bicing plans.

        **Needs:** sign-in.
        """
        return await self._http.send(_smou_routes.subscriptions())

    async def ride_stats(self) -> RideStats:
        """Return the account's Bicing totals.

        **Needs:** sign-in.
        """
        return await self._http.send(_smou_routes.ride_stats())

    async def bicing_link(self) -> smou.BicingLink:
        """Return how the SMOU account is linked to Bicing.

        **Needs:** sign-in.
        """
        session = self._http.credentials.signed_in()
        return await self._http.send(_smou_routes.bicing_link(session))

    async def user(self) -> User:
        """Return the SMOU account.

        **Needs:** sign-in.
        """
        session = self._http.credentials.signed_in()
        return await self._http.send(_smou_routes.user(session))

    async def active_services(self) -> list[smou.Service]:
        """Return the services that the account uses.

        **Needs:** sign-in.
        """
        session = self._http.credentials.signed_in()
        return await self._http.send(_smou_routes.active_services(session))

    async def services_status(self) -> ServicesStatus:
        """Return what is in use now in each service.

        **Needs:** sign-in.
        """
        return await self._http.send(_smou_routes.services_status())

    async def service_status(self, service: ServiceName) -> ServiceStatus:
        """Return what is in use now in one service.

        **Needs:** sign-in.
        """
        return await self._http.send(_smou_routes.service_status(service))

    async def payment_status(self) -> PaymentStatus:
        """Return what is owed to each service.

        **Needs:** sign-in.
        """
        session = self._http.credentials.signed_in()
        return await self._http.send(_smou_routes.payment_status(session))

    async def paid_subscriptions(self, service_id: int = 4) -> list[smou.PaidSubscription]:
        """Return subscriptions to one service, with their cost. Bicing is service 4.

        **Needs:** sign-in.
        """
        return await self._http.send(_smou_routes.paid_subscriptions(service_id))

    async def charging_plans(self) -> list[smou.ChargingPlan]:
        """Return the plans of Endolla, the city's car chargers.

        **Needs:** sign-in.
        """
        return await self._http.send(_smou_routes.charging_plans())

    async def tickets(self) -> list[Ticket]:
        """Return the charges from every service.

        SMOU often fails to answer this one completely, which raises BicingUnavailableError.

        **Needs:** sign-in.
        """
        return await self._http.send(_smou_routes.tickets())

    async def vehicles(self) -> list[PrivateVehicle]:
        """Return the person's own vehicles.

        **Needs:** sign-in.
        """
        return await self._http.send(_smou_routes.vehicles())

    async def payment_cards(self) -> list[PaymentCard]:
        """Return the saved payment cards.

        **Needs:** sign-in.
        """
        return await self._http.send(_smou_routes.payment_cards())

    async def bookmarks(self) -> list[Bookmark]:
        """Return the saved places.

        **Needs:** sign-in.
        """
        return await self._http.send(_smou_routes.bookmarks())

    async def legal(self) -> smou.Legal:
        """Return the policies, terms and consents, and which the account accepted.

        **Needs:** sign-in.
        """
        session = self._http.credentials.signed_in()
        return await self._http.send(_smou_routes.legal(session))

    async def bicing_legal(self) -> smou.Legal:
        """Return the same as ``legal``, from SMOU's route for its operator, BSM.

        **Needs:** sign-in.
        """
        session = self._http.credentials.signed_in()
        return await self._http.send(_smou_routes.bsm_legal(session))

    async def accepted_condition(self, service_id: int = 4) -> smou.ServiceCondition:
        """Return the terms of one service, and whether the account accepted them.

        Bicing is service 4.

        **Needs:** sign-in.
        """
        session = self._http.credentials.signed_in()
        return await self._http.send(_smou_routes.accepted_condition(session, service_id))

    async def movements(self) -> list[dict[str, Any]]:
        """Return movements. Always empty when we looked, so the fields are unknown.

        **Needs:** sign-in.
        """
        return await self._http.send(_smou_routes.movements())

    async def vehicle_cards(self) -> list[dict[str, Any]]:
        """Return vehicle cards. Always empty when we looked, so the fields are unknown.

        **Needs:** sign-in.
        """
        return await self._http.send(_smou_routes.vehicle_cards())

    async def incident_subjects(self) -> list[dict[str, Any]]:
        """Return the subjects of incident reports. Always empty when we looked.

        **Needs:** sign-in.
        """
        return await self._http.send(_smou_routes.incident_subjects())


class AsyncBicing(_Section):
    """Bicing's own account routes."""

    async def profile(self) -> Profile:
        """Return the Bicing account, and what it may do right now.

        **Needs:** sign-in and the API key.
        """
        return await self._http.send(_bicing_routes.profile())

    async def trips(self, *, period: TripPeriod = "all", page: int = 1) -> list[Trip]:
        """Return one page of up to 50 trips.

        Page 1 has the newest trips, but each page lists its own trips oldest first. A page past
        the end is empty.

        **Needs:** sign-in and the API key.
        """
        return await self._http.send(_bicing_routes.trips(period=period, page=page))

    async def open_trips(self) -> list[Trip]:
        """Return the rides in progress.

        **Needs:** sign-in and the API key.
        """
        return await self._http.send(_bicing_routes.open_trips())

    async def trip(self, trip_id: int) -> Trip:
        """Return one trip.

        Bicing answers an unknown ID with a server error, so it raises BicingUnavailableError.

        **Needs:** sign-in and the API key.
        """
        return await self._http.send(_bicing_routes.trip(trip_id))

    async def keys(self) -> list[Key]:
        """Return the account's cards and virtual keys. SMOU has them too, without the API key.

        **Needs:** sign-in and the API key.
        """
        return await self._http.send(_bicing_routes.keys())

    async def subscriptions(self) -> list[Subscription]:
        """Return current and past plans. SMOU has them too, without the API key.

        **Needs:** sign-in and the API key.
        """
        return await self._http.send(_bicing_routes.subscriptions())

    async def reservations(self) -> list[Reservation]:
        """Return the current reservations.

        **Needs:** sign-in and the API key.
        """
        return await self._http.send(_bicing_routes.reservations())

    async def reserve(self, station_id: str, bike_type: BikeType) -> Reservation:
        """Reserve a bike.

        It cannot be cancelled, and Bicing counts a strike if it is not used in time. Check
        ``accepted`` in the result: a refusal is not raised as an error.

        After **any** error, the bike may still be reserved. Check ``reservations`` before
        trying again.

        **Needs:** sign-in and the API key.
        """
        return await self._http.send(_bicing_routes.reserve(station_id, bike_type))

    async def unlock(self, qr_code: str, *, lat: float, lon: float) -> UnlockResult:
        """Ask Bicing to unlock the bike with this QR code, which starts a ride.

        ``lat`` and ``lon`` are where the rider is. To learn whether the bike really unlocked,
        call ``open_trips``, also after any error.

        **Needs:** sign-in and the API key.
        """
        return await self._http.send(_bicing_routes.unlock(qr_code, lat=lat, lon=lon))
