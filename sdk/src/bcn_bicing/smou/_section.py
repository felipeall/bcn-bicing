from datetime import datetime
from typing import Any

from .._section import Section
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


class Smou(Section):
    """SMOU, the city's mobility app that Bicing accounts belong to."""

    def bike_probabilities(self, at: datetime) -> list[Prediction]:
        """Return the predicted chance, from 0 to 1, of finding a bike at each station.

        **Needs:** nothing.
        """
        return self._http.send(predictions.bike_probabilities(at))

    def predicted_bikes(self, at: datetime) -> list[Prediction]:
        """Return the predicted number of bikes at each station.

        **Needs:** nothing.
        """
        return self._http.send(predictions.predicted_bikes(at))

    def app_settings(self) -> AppSettings:
        """Return the settings of the SMOU app.

        **Needs:** nothing.
        """
        return self._http.send(lists.app_settings())

    def web_settings(self) -> list[Setting]:
        """Return the settings of SMOU's website.

        **Needs:** nothing.
        """
        return self._http.send(lists.web_settings())

    def cities(self) -> list[City]:
        """Return the cities that SMOU shows.

        **Needs:** nothing.
        """
        return self._http.send(lists.cities())

    def countries(self) -> list[Country]:
        """Return the countries that SMOU knows.

        **Needs:** nothing.
        """
        return self._http.send(lists.countries())

    def services(self) -> list[Service]:
        """Return SMOU's services, such as Bicing and parking.

        **Needs:** nothing.
        """
        return self._http.send(lists.services())

    def zone_types(self) -> list[ZoneType]:
        """Return the types of zone, such as parking zones.

        **Needs:** nothing.
        """
        return self._http.send(lists.zone_types())

    def privacy_policies(self) -> list[PrivacyPolicy]:
        """Return SMOU's privacy policies.

        **Needs:** nothing.
        """
        return self._http.send(legal.privacy_policies())

    def service_conditions(self) -> list[ServiceCondition]:
        """Return the terms of each service.

        **Needs:** nothing.
        """
        return self._http.send(legal.service_conditions())

    def all_cities(self) -> list[City]:
        """Return every city, including those that SMOU does not show.

        **Needs:** sign-in.
        """
        return self._http.send(lists.all_cities())

    def electric_groups(self) -> list[ElectricGroup]:
        """Return the groups of electric vehicle.

        **Needs:** sign-in.
        """
        return self._http.send(lists.electric_groups())

    def card_statuses(self) -> list[CardStatus]:
        """Return the states that a payment card can have.

        **Needs:** sign-in.
        """
        return self._http.send(lists.card_statuses())

    def ticket_types(self) -> list[TicketType]:
        """Return the types of ticket.

        **Needs:** sign-in.
        """
        return self._http.send(lists.ticket_types())

    def keys(self) -> list[Key]:
        """Return the account's Bicing cards and virtual keys.

        **Needs:** sign-in.
        """
        return self._http.send(account.keys())

    def subscriptions(self) -> list[Subscription]:
        """Return current and past Bicing plans.

        **Needs:** sign-in.
        """
        return self._http.send(account.subscriptions())

    def ride_stats(self) -> RideStats:
        """Return the account's Bicing totals.

        **Needs:** sign-in.
        """
        return self._http.send(account.ride_stats())

    def bicing_link(self) -> BicingLink:
        """Return how the SMOU account is linked to Bicing.

        **Needs:** sign-in.
        """
        session = self._http.credentials.signed_in()
        return self._http.send(account.bicing_link(session))

    def user(self) -> User:
        """Return the SMOU account.

        **Needs:** sign-in.
        """
        session = self._http.credentials.signed_in()
        return self._http.send(account.user(session))

    def active_services(self) -> list[Service]:
        """Return the services that the account uses.

        **Needs:** sign-in.
        """
        session = self._http.credentials.signed_in()
        return self._http.send(account.active_services(session))

    def services_status(self) -> ServicesStatus:
        """Return what is in use now in each service.

        **Needs:** sign-in.
        """
        return self._http.send(account.services_status())

    def service_status(self, service: ServiceName) -> ServiceStatus:
        """Return what is in use now in one service.

        **Needs:** sign-in.
        """
        return self._http.send(account.service_status(service))

    def payment_status(self) -> PaymentStatus:
        """Return what is owed to each service.

        **Needs:** sign-in.
        """
        session = self._http.credentials.signed_in()
        return self._http.send(account.payment_status(session))

    def paid_subscriptions(self, service_id: int = 4) -> list[PaidSubscription]:
        """Return subscriptions to one service, with their cost. Bicing is service 4.

        **Needs:** sign-in.
        """
        return self._http.send(account.paid_subscriptions(service_id))

    def charging_plans(self) -> list[ChargingPlan]:
        """Return the plans of Endolla, the city's car chargers.

        **Needs:** sign-in.
        """
        return self._http.send(account.charging_plans())

    def tickets(self) -> list[Ticket]:
        """Return the charges from every service.

        SMOU often fails to answer this one completely, which raises BicingUnavailableError.

        **Needs:** sign-in.
        """
        return self._http.send(account.tickets())

    def vehicles(self) -> list[PrivateVehicle]:
        """Return the person's own vehicles.

        **Needs:** sign-in.
        """
        return self._http.send(account.vehicles())

    def payment_cards(self) -> list[PaymentCard]:
        """Return the saved payment cards.

        **Needs:** sign-in.
        """
        return self._http.send(account.payment_cards())

    def bookmarks(self) -> list[Bookmark]:
        """Return the saved places.

        **Needs:** sign-in.
        """
        return self._http.send(account.bookmarks())

    def legal(self) -> Legal:
        """Return the policies, terms and consents, and which the account accepted.

        **Needs:** sign-in.
        """
        session = self._http.credentials.signed_in()
        return self._http.send(legal.legal(session))

    def bicing_legal(self) -> Legal:
        """Return the same as ``legal``, from SMOU's route for its operator, BSM.

        **Needs:** sign-in.
        """
        session = self._http.credentials.signed_in()
        return self._http.send(legal.bsm_legal(session))

    def accepted_condition(self, service_id: int = 4) -> ServiceCondition:
        """Return the terms of one service, and whether the account accepted them.

        Bicing is service 4.

        **Needs:** sign-in.
        """
        session = self._http.credentials.signed_in()
        return self._http.send(legal.accepted_condition(session, service_id))

    def movements(self) -> list[dict[str, Any]]:
        """Return movements. Always empty when we looked, so the fields are unknown.

        **Needs:** sign-in.
        """
        return self._http.send(account.movements())

    def vehicle_cards(self) -> list[dict[str, Any]]:
        """Return vehicle cards. Always empty when we looked, so the fields are unknown.

        **Needs:** sign-in.
        """
        return self._http.send(account.vehicle_cards())

    def incident_subjects(self) -> list[dict[str, Any]]:
        """Return the subjects of incident reports. Always empty when we looked.

        **Needs:** sign-in.
        """
        return self._http.send(lists.incident_subjects())
