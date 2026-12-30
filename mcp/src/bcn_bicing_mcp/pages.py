"""The pages for a person: connecting SMOU, and confirming a reservation.

The browser sends the SMOU password straight to SMOU.
"""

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


def connect(
    *, server: str, scripts: str, session: str, login: dict[str, str] | None = None
) -> Response:
    """``session`` is where the page sends the SMOU session."""
    smou = _smou()
    config = {"server": server, "session": session, "login": login, "smou": smou}
    return _page("connect", "Connect SMOU", scripts, config, also=smou["address"])


def reserve(*, scripts: str, login: dict[str, str]) -> Response:
    return _page("reserve", "Reserve a bike", scripts, {"login": login})


def script(name: str) -> Response | None:
    """One of the pages' scripts. They must all be served from ``scripts``."""
    if name not in ("common.js", "connect.js", "reserve.js"):
        return None
    return _answer((_FILES / name).read_text("utf-8"), "text/javascript")


def _page(
    name: str, title: str, scripts: str, config: dict[str, Any], *, also: str | None = None
) -> Response:
    """``also`` is an address on another server that the page may send requests to."""
    html = (_FILES / "page.html").read_text("utf-8")
    html = html.replace("TITLE", title).replace("SCRIPT", f"{scripts}/{name}.js")
    html = html.replace("BODY", (_FILES / f"{name}.html").read_text("utf-8"))
    # Written like this, no value can end the script element early.
    html = html.replace("CONFIG", json.dumps(config).replace("<", "\\u003c"))
    other = ""
    if also:
        address = urlsplit(also)
        other = f" {address.scheme}://{address.netloc}"
    policy = (
        "default-src 'none'; script-src 'self'; style-src 'unsafe-inline'; "
        f"connect-src 'self'{other}; "
        "form-action 'none'; base-uri 'none'; frame-ancestors 'none'"
    )
    return _answer(html, "text/html", {"Content-Security-Policy": policy})


def _answer(content: str, media_type: str, headers: dict[str, str] | None = None) -> Response:
    always = {
        "Cache-Control": "no-store",
        "Referrer-Policy": "no-referrer",
        "X-Content-Type-Options": "nosniff",
    }
    return Response(content, media_type=media_type, headers=always | (headers or {}))
