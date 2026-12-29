"""One section of the client for each source. Every method says what it needs."""

from datetime import datetime
from typing import Any

from . import gbfs_v1, gbfs_v2, gbfs_v3, maps, smou, website
from ._http import SyncHttp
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
    def __init__(self, http: SyncHttp) -> None:
        self._http = http


class GbfsV3(_Section):
    """GBFS 3.0, the newest version. Text comes in every language at once."""

    def feeds(self) -> list[gbfs_v3.FeedLink]:
        """Return the feeds this version offers.

        **Needs:** nothing.
        """
        return self._http.send(_gbfs_routes.V3_FEEDS)

    def versions(self) -> list[gbfs_v3.Version]:
        """Return the GBFS versions that Bicing offers.

        **Needs:** nothing.
        """
        return self._http.send(_gbfs_routes.V3_VERSIONS)

    def station_information(self) -> list[gbfs_v3.StationInformation]:
        """Return where every station is.

        **Needs:** nothing.
        """
        return self._http.send(_gbfs_routes.V3_STATION_INFORMATION)

    def station_status(self) -> list[gbfs_v3.StationStatus]:
        """Return what is at every station now.

        **Needs:** nothing.
        """
        return self._http.send(_gbfs_routes.V3_STATION_STATUS)

    def vehicle_types(self) -> list[gbfs_v3.VehicleType]:
        """Return the types of bike.

        **Needs:** nothing.
        """
        return self._http.send(_gbfs_routes.V3_VEHICLE_TYPES)

    def system_information(self) -> gbfs_v3.SystemInformation:
        """Return facts about Bicing itself.

        **Needs:** nothing.
        """
        return self._http.send(_gbfs_routes.V3_SYSTEM_INFORMATION)

    def pricing_plans(self) -> list[gbfs_v3.PricingPlan]:
        """Return what each plan costs.

        **Needs:** nothing.
        """
        return self._http.send(_gbfs_routes.V3_PRICING_PLANS)

    def regions(self) -> list[dict[str, Any]]:
        """Return the regions. Always empty when we looked.

        **Needs:** nothing.
        """
        return self._http.send(_gbfs_routes.V3_REGIONS)

    def geofencing_zones(self) -> dict[str, Any]:
        """Return the zones with special rules. Always empty when we looked.

        **Needs:** nothing.
        """
        return self._http.send(_gbfs_routes.V3_GEOFENCING_ZONES)


class GbfsV2(_Section):
    """GBFS 2.3. It adds altitude and a status for each station."""

    def feeds(self, *, language: Language = "en") -> list[gbfs_v2.FeedLink]:
        """Return the feeds this version offers.

        **Needs:** nothing.
        """
        return self._http.send(_gbfs_routes.v2_feeds(language))

    def versions(self) -> list[gbfs_v2.Version]:
        """Return the GBFS versions that Bicing offers.

        **Needs:** nothing.
        """
        return self._http.send(_gbfs_routes.V2_VERSIONS)

    def station_information(self, *, language: Language = "en") -> list[gbfs_v2.StationInformation]:
        """Return where every station is.

        **Needs:** nothing.
        """
        return self._http.send(_gbfs_routes.v2_station_information(language))

    def station_status(self, *, language: Language = "en") -> list[gbfs_v2.StationStatus]:
        """Return what is at every station now.

        **Needs:** nothing.
        """
        return self._http.send(_gbfs_routes.v2_station_status(language))

    def vehicle_types(self, *, language: Language = "en") -> list[gbfs_v2.VehicleType]:
        """Return the types of bike.

        **Needs:** nothing.
        """
        return self._http.send(_gbfs_routes.v2_vehicle_types(language))

    def system_information(self, *, language: Language = "en") -> gbfs_v2.SystemInformation:
        """Return facts about Bicing itself.

        **Needs:** nothing.
        """
        return self._http.send(_gbfs_routes.v2_system_information(language))

    def pricing_plans(self, *, language: Language = "en") -> list[gbfs_v2.PricingPlan]:
        """Return what each plan costs.

        **Needs:** nothing.
        """
        return self._http.send(_gbfs_routes.v2_pricing_plans(language))

    def regions(self, *, language: Language = "en") -> list[dict[str, Any]]:
        """Return the regions. Always empty when we looked.

        **Needs:** nothing.
        """
        return self._http.send(_gbfs_routes.v2_regions(language))

    def geofencing_zones(self, *, language: Language = "en") -> dict[str, Any]:
        """Return the zones with special rules. Always empty when we looked.

        **Needs:** nothing.
        """
        return self._http.send(_gbfs_routes.v2_geofencing_zones(language))


class GbfsV1(_Section):
    """GBFS 1.1, the oldest version."""

    def feeds(self, *, language: Language = "en") -> list[gbfs_v1.FeedLink]:
        """Return the feeds this version offers.

        **Needs:** nothing.
        """
        return self._http.send(_gbfs_routes.v1_feeds(language))

    def station_information(self, *, language: Language = "en") -> list[gbfs_v1.StationInformation]:
        """Return where every station is.

        **Needs:** nothing.
        """
        return self._http.send(_gbfs_routes.v1_station_information(language))

    def station_status(self, *, language: Language = "en") -> list[gbfs_v1.StationStatus]:
        """Return what is at every station now.

        **Needs:** nothing.
        """
        return self._http.send(_gbfs_routes.v1_station_status(language))

    def system_information(self, *, language: Language = "en") -> gbfs_v1.SystemInformation:
        """Return facts about Bicing itself.

        **Needs:** nothing.
        """
        return self._http.send(_gbfs_routes.v1_system_information(language))

    def pricing_plans(self, *, language: Language = "en") -> list[gbfs_v1.PricingPlan]:
        """Return what each plan costs.

        **Needs:** nothing.
        """
        return self._http.send(_gbfs_routes.v1_pricing_plans(language))

    def regions(self, *, language: Language = "en") -> list[dict[str, Any]]:
        """Return the regions. Always empty when we looked.

        **Needs:** nothing.
        """
        return self._http.send(_gbfs_routes.v1_regions(language))


class Gbfs:
    """Bicing's feeds in the open GBFS standard, in every version it offers."""

    def __init__(self, http: SyncHttp) -> None:
        self.v3 = GbfsV3(http)
        self.v2 = GbfsV2(http)
        self.v1 = GbfsV1(http)


class Website(_Section):
    """Bicing's website."""

    def stations(self) -> list[website.Station]:
        """Return every station, as the website's map shows it.

        **Needs:** nothing.
        """
        return self._http.send(_website_routes.STATIONS)


class Maps(_Section):
    """The maps in the SMOU app."""

    def station_availability(self) -> list[maps.StationAvailability]:
        """Return what is at every station now, as the app shows it.

        **Needs:** nothing.
        """
        return self._http.send(_maps_routes.STATION_AVAILABILITY)

    def bicing_stations(self) -> list[maps.BicingStation]:
        """Return every Bicing station, with its altitude and status.

        **Needs:** nothing.
        """
        return self._http.send(_maps_routes.BICING_STATIONS)

    def ambici_stations(self) -> list[maps.AmbiciStation]:
        """Return every station of AMBici, the metropolitan bikes.

        **Needs:** nothing.
        """
        return self._http.send(_maps_routes.AMBICI_STATIONS)


class Smou(_Section):
    """SMOU, the city's mobility app that Bicing accounts belong to."""

    def bike_probabilities(self, at: datetime) -> list[Prediction]:
        """Return the predicted chance, from 0 to 1, of finding a bike at each station.

        **Needs:** nothing.
        """
        return self._http.send(_smou_routes.bike_probabilities(at))

    def predicted_bikes(self, at: datetime) -> list[Prediction]:
        """Return the predicted number of bikes at each station.

        **Needs:** nothing.
        """
        return self._http.send(_smou_routes.predicted_bikes(at))

    def app_settings(self) -> smou.AppSettings:
        """Return the settings of the SMOU app.

        **Needs:** nothing.
        """
        return self._http.send(_smou_routes.app_settings())

    def web_settings(self) -> list[smou.Setting]:
        """Return the settings of SMOU's website.

        **Needs:** nothing.
        """
        return self._http.send(_smou_routes.web_settings())

    def cities(self) -> list[smou.City]:
        """Return the cities that SMOU shows.

        **Needs:** nothing.
        """
        return self._http.send(_smou_routes.cities())

    def countries(self) -> list[smou.Country]:
        """Return the countries that SMOU knows.

        **Needs:** nothing.
        """
        return self._http.send(_smou_routes.countries())

    def services(self) -> list[smou.Service]:
        """Return SMOU's services, such as Bicing and parking.

        **Needs:** nothing.
        """
        return self._http.send(_smou_routes.services())

    def zone_types(self) -> list[smou.ZoneType]:
        """Return the types of zone, such as parking zones.

        **Needs:** nothing.
        """
        return self._http.send(_smou_routes.zone_types())

    def privacy_policies(self) -> list[smou.PrivacyPolicy]:
        """Return SMOU's privacy policies.

        **Needs:** nothing.
        """
        return self._http.send(_smou_routes.privacy_policies())

    def service_conditions(self) -> list[smou.ServiceCondition]:
        """Return the terms of each service.

        **Needs:** nothing.
        """
        return self._http.send(_smou_routes.service_conditions())

    def all_cities(self) -> list[smou.City]:
        """Return every city, including those that SMOU does not show.

        **Needs:** sign-in.
        """
        return self._http.send(_smou_routes.all_cities())

    def electric_groups(self) -> list[smou.ElectricGroup]:
        """Return the groups of electric vehicle.

        **Needs:** sign-in.
        """
        return self._http.send(_smou_routes.electric_groups())

    def card_statuses(self) -> list[smou.CardStatus]:
        """Return the states that a payment card can have.

        **Needs:** sign-in.
        """
        return self._http.send(_smou_routes.card_statuses())

    def ticket_types(self) -> list[smou.TicketType]:
        """Return the types of ticket.

        **Needs:** sign-in.
        """
        return self._http.send(_smou_routes.ticket_types())

    def keys(self) -> list[Key]:
        """Return the account's Bicing cards and virtual keys.

        **Needs:** sign-in.
        """
        return self._http.send(_smou_routes.keys())

    def subscriptions(self) -> list[Subscription]:
        """Return current and past Bicing plans.

        **Needs:** sign-in.
        """
        return self._http.send(_smou_routes.subscriptions())

    def ride_stats(self) -> RideStats:
        """Return the account's Bicing totals.

        **Needs:** sign-in.
        """
        return self._http.send(_smou_routes.ride_stats())

    def bicing_link(self) -> smou.BicingLink:
        """Return how the SMOU account is linked to Bicing.

        **Needs:** sign-in.
        """
        session = self._http.credentials.signed_in()
        return self._http.send(_smou_routes.bicing_link(session))

    def user(self) -> User:
        """Return the SMOU account.

        **Needs:** sign-in.
        """
        session = self._http.credentials.signed_in()
        return self._http.send(_smou_routes.user(session))

    def active_services(self) -> list[smou.Service]:
        """Return the services that the account uses.

        **Needs:** sign-in.
        """
        session = self._http.credentials.signed_in()
        return self._http.send(_smou_routes.active_services(session))

    def services_status(self) -> ServicesStatus:
        """Return what is in use now in each service.

        **Needs:** sign-in.
        """
        return self._http.send(_smou_routes.services_status())

    def service_status(self, service: ServiceName) -> ServiceStatus:
        """Return what is in use now in one service.

        **Needs:** sign-in.
        """
        return self._http.send(_smou_routes.service_status(service))

    def payment_status(self) -> PaymentStatus:
        """Return what is owed to each service.

        **Needs:** sign-in.
        """
        session = self._http.credentials.signed_in()
        return self._http.send(_smou_routes.payment_status(session))

    def paid_subscriptions(self, service_id: int = 4) -> list[smou.PaidSubscription]:
        """Return subscriptions to one service, with their cost. Bicing is service 4.

        **Needs:** sign-in.
        """
        return self._http.send(_smou_routes.paid_subscriptions(service_id))

    def charging_plans(self) -> list[smou.ChargingPlan]:
        """Return the plans of Endolla, the city's car chargers.

        **Needs:** sign-in.
        """
        return self._http.send(_smou_routes.charging_plans())

    def tickets(self) -> list[Ticket]:
        """Return the charges from every service.

        SMOU often fails to answer this one completely, which raises BicingUnavailableError.

        **Needs:** sign-in.
        """
        return self._http.send(_smou_routes.tickets())

    def vehicles(self) -> list[PrivateVehicle]:
        """Return the person's own vehicles.

        **Needs:** sign-in.
        """
        return self._http.send(_smou_routes.vehicles())

    def payment_cards(self) -> list[PaymentCard]:
        """Return the saved payment cards.

        **Needs:** sign-in.
        """
        return self._http.send(_smou_routes.payment_cards())

    def bookmarks(self) -> list[Bookmark]:
        """Return the saved places.

        **Needs:** sign-in.
        """
        return self._http.send(_smou_routes.bookmarks())

    def legal(self) -> smou.Legal:
        """Return the policies, terms and consents, and which the account accepted.

        **Needs:** sign-in.
        """
        session = self._http.credentials.signed_in()
        return self._http.send(_smou_routes.legal(session))

    def bicing_legal(self) -> smou.Legal:
        """Return the same as ``legal``, from SMOU's route for its operator, BSM.

        **Needs:** sign-in.
        """
        session = self._http.credentials.signed_in()
        return self._http.send(_smou_routes.bsm_legal(session))

    def accepted_condition(self, service_id: int = 4) -> smou.ServiceCondition:
        """Return the terms of one service, and whether the account accepted them.

        Bicing is service 4.

        **Needs:** sign-in.
        """
        session = self._http.credentials.signed_in()
        return self._http.send(_smou_routes.accepted_condition(session, service_id))

    def movements(self) -> list[dict[str, Any]]:
        """Return movements. Always empty when we looked, so the fields are unknown.

        **Needs:** sign-in.
        """
        return self._http.send(_smou_routes.movements())

    def vehicle_cards(self) -> list[dict[str, Any]]:
        """Return vehicle cards. Always empty when we looked, so the fields are unknown.

        **Needs:** sign-in.
        """
        return self._http.send(_smou_routes.vehicle_cards())

    def incident_subjects(self) -> list[dict[str, Any]]:
        """Return the subjects of incident reports. Always empty when we looked.

        **Needs:** sign-in.
        """
        return self._http.send(_smou_routes.incident_subjects())


class Bicing(_Section):
    """Bicing's own account routes."""

    def profile(self) -> Profile:
        """Return the Bicing account, and what it may do right now.

        **Needs:** sign-in and the API key.
        """
        return self._http.send(_bicing_routes.profile())

    def trips(self, *, period: TripPeriod = "all", page: int = 1) -> list[Trip]:
        """Return one page of up to 50 trips.

        Page 1 has the newest trips, but each page lists its own trips oldest first. A page past
        the end is empty.

        **Needs:** sign-in and the API key.
        """
        return self._http.send(_bicing_routes.trips(period=period, page=page))

    def open_trips(self) -> list[Trip]:
        """Return the rides in progress.

        **Needs:** sign-in and the API key.
        """
        return self._http.send(_bicing_routes.open_trips())

    def trip(self, trip_id: int) -> Trip:
        """Return one trip.

        Bicing answers an unknown ID with a server error, so it raises BicingUnavailableError.

        **Needs:** sign-in and the API key.
        """
        return self._http.send(_bicing_routes.trip(trip_id))

    def keys(self) -> list[Key]:
        """Return the account's cards and virtual keys. SMOU has them too, without the API key.

        **Needs:** sign-in and the API key.
        """
        return self._http.send(_bicing_routes.keys())

    def subscriptions(self) -> list[Subscription]:
        """Return current and past plans. SMOU has them too, without the API key.

        **Needs:** sign-in and the API key.
        """
        return self._http.send(_bicing_routes.subscriptions())

    def reservations(self) -> list[Reservation]:
        """Return the current reservations.

        **Needs:** sign-in and the API key.
        """
        return self._http.send(_bicing_routes.reservations())

    def reserve(self, station_id: str, bike_type: BikeType) -> Reservation:
        """Reserve a bike.

        It cannot be cancelled, and Bicing counts a strike if it is not used in time. Check
        ``accepted`` in the result: a refusal is not raised as an error.

        After **any** error, the bike may still be reserved. Check ``reservations`` before
        trying again.

        **Needs:** sign-in and the API key.
        """
        return self._http.send(_bicing_routes.reserve(station_id, bike_type))

    def unlock(self, qr_code: str, *, lat: float, lon: float) -> UnlockResult:
        """Ask Bicing to unlock the bike with this QR code, which starts a ride.

        ``lat`` and ``lon`` are where the rider is. To learn whether the bike really unlocked,
        call ``open_trips``, also after any error.

        **Needs:** sign-in and the API key.
        """
        return self._http.send(_bicing_routes.unlock(qr_code, lat=lat, lon=lon))
