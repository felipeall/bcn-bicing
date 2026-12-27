import pytest

from app.core.config import Settings


@pytest.mark.parametrize(("key", "has_private_routes"), [("", False), ("api-key", True)])
def test_the_bicing_key_turns_the_private_routes_on(key: str, has_private_routes: bool) -> None:
    settings = Settings(_env_file=None, BICING_API_KEY=key)
    assert settings.has_private_routes is has_private_routes
