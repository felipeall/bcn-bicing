"""The page where a person connects SMOU. The browser sends the password straight to SMOU."""

import json
from importlib.resources import files
from typing import Any
from urllib.parse import urlsplit

from starlette.responses import Response

# The SDK does not offer this as public API. A test fails if it changes.
from bcn_bicing.providers.smou.routes.sign_in import sign_in

_FILES = files(__package__) / "page"


def _smou() -> dict[str, Any]:
    """What the browser needs to sign in to SMOU, without the email and password."""
    request = sign_in("email", "password")
    form = {k: v for k, v in (request.form or {}).items() if k not in ("username", "password")}
    refusal = next(code for code in request.refusals or () if isinstance(code, str))
    return {
        "address": request.url,
        "headers": dict(request.headers),
        "form": form,
        "refusal": refusal,
    }


def page(
    *, server: str, script: str, session: str, login: dict[str, str] | None = None
) -> Response:
    """``session`` is where the page sends the SMOU session, and ``script`` where script() is."""
    smou = _smou()
    config = {"server": server, "session": session, "login": login, "smou": smou}
    html = (_FILES / "connect.html").read_text("utf-8")
    # Written like this, no value can end the script element early.
    html = html.replace("CONFIG", json.dumps(config).replace("<", "\\u003c"))
    html = html.replace("SCRIPT", script)
    address = urlsplit(smou["address"])
    policy = (
        "default-src 'none'; script-src 'self'; style-src 'unsafe-inline'; "
        f"connect-src 'self' {address.scheme}://{address.netloc}; "
        "form-action 'none'; base-uri 'none'; frame-ancestors 'none'"
    )
    return _answer(html, "text/html", {"Content-Security-Policy": policy})


def script() -> Response:
    return _answer((_FILES / "connect.js").read_text("utf-8"), "text/javascript")


def _answer(content: str, media_type: str, headers: dict[str, str] | None = None) -> Response:
    always = {
        "Cache-Control": "no-store",
        "Referrer-Policy": "no-referrer",
        "X-Content-Type-Options": "nosniff",
    }
    return Response(content, media_type=media_type, headers=always | (headers or {}))
