"""The feeds, and facts about Bicing itself."""

from ....._core.model import ProviderModel


class PricingPlan(ProviderModel):
    plan_id: str
    name: str | None = None
    currency: str
    price: float
    description: str | None = None
    is_taxable: bool | None = None
