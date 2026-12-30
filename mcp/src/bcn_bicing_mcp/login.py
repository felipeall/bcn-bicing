"""Who is calling, and whether they may use the server."""

from fastmcp.exceptions import ToolError
from fastmcp.server.dependencies import get_access_token


class AllowedPerson:
    """Returns the ID of the person calling, and raises if they may not use the server.

    By then, FastMCP has checked that our login service issued the token for this server.
    """

    def __init__(self, allowed_users: str) -> None:
        self._anyone = allowed_users.strip() == "*"
        self._allowed = {user.strip() for user in allowed_users.split(",")} - {"", "*"}

    def __call__(self) -> str:
        token = get_access_token()
        claims = token.claims if token else {}
        person = claims.get("sub")
        # The login service also signs tokens for agents that act without a person. FastMCP lets
        # those through, and tokens that never expire.
        if (
            not person
            or not isinstance(person, str)
            or "exp" not in claims
            or claims.get("sub_profile") == "ai_agent"
        ):
            raise ToolError("Nobody is signed in to this server.")
        return self.check(person)

    def check(self, person: str) -> str:
        """Returns the person, and raises if they may not use the server."""
        if not self._anyone and person not in self._allowed:
            raise ToolError(
                "This server is not open to this user. Its owner can allow them, with this ID: "
                f"{person}"
            )
        return person


def app_of_token() -> str | None:
    """The app that the caller's token was issued to, or None if the token does not say."""
    token = get_access_token()
    app = token.claims.get("client_id") if token else None
    return app if isinstance(app, str) else None
