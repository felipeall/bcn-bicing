from datetime import datetime
from typing import Any

from .._section import AsyncSection
from ..bicing.models import Key, Subscription
from ._routes import account, legal, lists, predictions
from ._routes.account import ServiceName
from .models import (
    AppSettings,
    BicingLink,
    Bookmark,
    CardStatus,
    ChargingPlan,
    City,
    Country,
    ElectricGroup,
    Legal,
    PaidSubscription,
    PaymentCard,
    PaymentStatus,
    Prediction,
    PrivacyPolicy,
    PrivateVehicle,
    RideStats,
    Service,
    ServiceCondition,
    ServicesStatus,
    ServiceStatus,
    Setting,
    Ticket,
    TicketType,
    User,
    ZoneType,
)


class AsyncSmou(AsyncSection):
    """SMOU, the city's mobility app that Bicing accounts belong to."""

    async def bike_probabilities(self, at: datetime) -> list[Prediction]:
        """Return the predicted chance, from 0 to 1, of finding a bike at each station.

        **Needs:** nothing.
        """
        return await self._http.send(predictions.bike_probabilities(at))

    async def predicted_bikes(self, at: datetime) -> list[Prediction]:
        """Return the predicted number of bikes at each station.

        **Needs:** nothing.
        """
        return await self._http.send(predictions.predicted_bikes(at))

    async def app_settings(self) -> AppSettings:
        """Return the settings of the SMOU app.

        **Needs:** nothing.
        """
        return await self._http.send(lists.app_settings())

    async def web_settings(self) -> list[Setting]:
        """Return the settings of SMOU's website.

        **Needs:** nothing.
        """
        return await self._http.send(lists.web_settings())

    async def cities(self) -> list[City]:
        """Return the cities that SMOU shows.

        **Needs:** nothing.
        """
        return await self._http.send(lists.cities())

    async def countries(self) -> list[Country]:
        """Return the countries that SMOU knows.

        **Needs:** nothing.
        """
        return await self._http.send(lists.countries())

    async def services(self) -> list[Service]:
        """Return SMOU's services, such as Bicing and parking.

        **Needs:** nothing.
        """
        return await self._http.send(lists.services())

    async def zone_types(self) -> list[ZoneType]:
        """Return the types of zone, such as parking zones.

        **Needs:** nothing.
        """
        return await self._http.send(lists.zone_types())

    async def privacy_policies(self) -> list[PrivacyPolicy]:
        """Return SMOU's privacy policies.

        **Needs:** nothing.
        """
        return await self._http.send(legal.privacy_policies())

    async def service_conditions(self) -> list[ServiceCondition]:
        """Return the terms of each service.

        **Needs:** nothing.
        """
        return await self._http.send(legal.service_conditions())

    async def all_cities(self) -> list[City]:
        """Return every city, including those that SMOU does not show.

        **Needs:** sign-in.
        """
        return await self._http.send(lists.all_cities())

    async def electric_groups(self) -> list[ElectricGroup]:
        """Return the groups of electric vehicle.

        **Needs:** sign-in.
        """
        return await self._http.send(lists.electric_groups())

    async def card_statuses(self) -> list[CardStatus]:
        """Return the states that a payment card can have.

        **Needs:** sign-in.
        """
        return await self._http.send(lists.card_statuses())

    async def ticket_types(self) -> list[TicketType]:
        """Return the types of ticket.

        **Needs:** sign-in.
        """
        return await self._http.send(lists.ticket_types())

    async def keys(self) -> list[Key]:
        """Return the account's Bicing cards and virtual keys.

        **Needs:** sign-in.
        """
        return await self._http.send(account.keys())

    async def subscriptions(self) -> list[Subscription]:
        """Return current and past Bicing plans.

        **Needs:** sign-in.
        """
        return await self._http.send(account.subscriptions())

    async def ride_stats(self) -> RideStats:
        """Return the account's Bicing totals.

        **Needs:** sign-in.
        """
        return await self._http.send(account.ride_stats())

    async def bicing_link(self) -> BicingLink:
        """Return how the SMOU account is linked to Bicing.

        **Needs:** sign-in.
        """
        session = self._http.credentials.signed_in()
        return await self._http.send(account.bicing_link(session))

    async def user(self) -> User:
        """Return the SMOU account.

        **Needs:** sign-in.
        """
        session = self._http.credentials.signed_in()
        return await self._http.send(account.user(session))

    async def active_services(self) -> list[Service]:
        """Return the services that the account uses.

        **Needs:** sign-in.
        """
        session = self._http.credentials.signed_in()
        return await self._http.send(account.active_services(session))

    async def services_status(self) -> ServicesStatus:
        """Return what is in use now in each service.

        **Needs:** sign-in.
        """
        return await self._http.send(account.services_status())

    async def service_status(self, service: ServiceName) -> ServiceStatus:
        """Return what is in use now in one service.

        **Needs:** sign-in.
        """
        return await self._http.send(account.service_status(service))

    async def payment_status(self) -> PaymentStatus:
        """Return what is owed to each service.

        **Needs:** sign-in.
        """
        session = self._http.credentials.signed_in()
        return await self._http.send(account.payment_status(session))

    async def paid_subscriptions(self, service_id: int = 4) -> list[PaidSubscription]:
        """Return subscriptions to one service, with their cost. Bicing is service 4.

        **Needs:** sign-in.
        """
        return await self._http.send(account.paid_subscriptions(service_id))

    async def charging_plans(self) -> list[ChargingPlan]:
        """Return the plans of Endolla, the city's car chargers.

        **Needs:** sign-in.
        """
        return await self._http.send(account.charging_plans())

    async def tickets(self) -> list[Ticket]:
        """Return the charges from every service.

        SMOU often fails to answer this one completely, which raises BicingUnavailableError.

        **Needs:** sign-in.
        """
        return await self._http.send(account.tickets())

    async def vehicles(self) -> list[PrivateVehicle]:
        """Return the person's own vehicles.

        **Needs:** sign-in.
        """
        return await self._http.send(account.vehicles())

    async def payment_cards(self) -> list[PaymentCard]:
        """Return the saved payment cards.

        **Needs:** sign-in.
        """
        return await self._http.send(account.payment_cards())

    async def bookmarks(self) -> list[Bookmark]:
        """Return the saved places.

        **Needs:** sign-in.
        """
        return await self._http.send(account.bookmarks())

    async def legal(self) -> Legal:
        """Return the policies, terms and consents, and which the account accepted.

        **Needs:** sign-in.
        """
        session = self._http.credentials.signed_in()
        return await self._http.send(legal.legal(session))

    async def bicing_legal(self) -> Legal:
        """Return the same as ``legal``, from SMOU's route for its operator, BSM.

        **Needs:** sign-in.
        """
        session = self._http.credentials.signed_in()
        return await self._http.send(legal.bsm_legal(session))

    async def accepted_condition(self, service_id: int = 4) -> ServiceCondition:
        """Return the terms of one service, and whether the account accepted them.

        Bicing is service 4.

        **Needs:** sign-in.
        """
        session = self._http.credentials.signed_in()
        return await self._http.send(legal.accepted_condition(session, service_id))

    async def movements(self) -> list[dict[str, Any]]:
        """Return movements. Always empty when we looked, so the fields are unknown.

        **Needs:** sign-in.
        """
        return await self._http.send(account.movements())

    async def vehicle_cards(self) -> list[dict[str, Any]]:
        """Return vehicle cards. Always empty when we looked, so the fields are unknown.

        **Needs:** sign-in.
        """
        return await self._http.send(account.vehicle_cards())

    async def incident_subjects(self) -> list[dict[str, Any]]:
        """Return the subjects of incident reports. Always empty when we looked.

        **Needs:** sign-in.
        """
        return await self._http.send(lists.incident_subjects())
