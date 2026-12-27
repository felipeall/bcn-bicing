from fastapi import APIRouter

from app.api.deps import AccountDep, UpstreamDep
from app.models import Me

router = APIRouter(prefix="/me", tags=["account"])


@router.get("")
async def read_me(account: AccountDep, upstream: UpstreamDep) -> Me:
    """Whether your Bicing account can reserve and rent right now."""
    return await account.call(upstream.get_me)
