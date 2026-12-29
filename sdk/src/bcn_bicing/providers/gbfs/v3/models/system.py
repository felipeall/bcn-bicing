"""The feeds, and facts about Bicing itself."""

from ....._core.model import SourceModel
from ...models import MinutePrice
from .stations import Text


class SystemInformation(SourceModel):
    system_id: str
    timezone: str
    languages: list[str] = []
    name: list[Text] = []
    opening_hours: str | None = None
    feed_contact_email: str | None = None


class PricingPlan(SourceModel):
    plan_id: str
    name: list[Text] = []
    currency: str
    price: float
    description: list[Text] = []
    is_taxable: bool | None = None
    per_min_pricing: list[MinutePrice] = []
