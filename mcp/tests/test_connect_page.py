"""The hosted page where people connect SMOU. Its script needs a browser, so it is not run here."""

import json
from importlib.resources import files
from typing import Any

import httpx2
from hosted_helpers import AUTHKIT, PUBLIC, Hosted, make_token, page_config, send, use
from mcp_helpers import Upstream, make_session

from bcn_bicing_mcp.pages import connect

VERIFIER = "v" * 43


async def get(path: str) -> httpx2.Response:
    async with httpx2.AsyncClient() as http:
        return await http.get(f"{PUBLIC}{path}")


async def ask_token(body: Any) -> httpx2.Response:
    async with httpx2.AsyncClient() as http:
        return await http.post(f"{PUBLIC}/pages/token", json={"page": "connect"} | body)


def test_knows_where_to_sign_in(hosted: Hosted) -> None:
    async def work() -> None:
        config = page_config(await get("/connect"))
        assert config["server"] == "mcp.example.com"
        assert config["login"] == {
            "page": "connect",
            "address": f"{AUTHKIT}/oauth2/authorize",
            "issuer": AUTHKIT,
            "client_id": "c1",
            "redirect_uri": f"{PUBLIC}/connect",
            # So the token is only good for this server.
            "resource": f"{PUBLIC}/mcp",
        }
        await get("/connect")

    hosted.run(work)
    # The pages are one app for the login service, however often they are opened.
    assert [app["redirect_uris"] for app in hosted.login.registered] == [
        [f"{PUBLIC}/connect", f"{PUBLIC}/reserve"]
    ]


def test_sends_the_password_to_smou_only(hosted: Hosted, upstream: Upstream) -> None:
    async def work() -> httpx2.Response:
        return await get("/connect")

    page = hosted.run(work)
    # The same sign-in as the SDK's.
    assert page_config(page)["smou"] == {
        "address": "https://api.bsmsa.eu/ext/srvl/bsm/maas/app/v5/oauth/token",
        "headers": {"Authorization": "Basic d2ViOnNlY3JldA==", "x-app-version": "zu_smou-6.0.0"},
        "form": {"grant_type": "password", "client_id": "web"},
        "refusal": "error_201",
    }
    policy = page.headers["content-security-policy"]
    assert "connect-src 'self' https://api.bsmsa.eu;" in policy
    assert "form-action 'none'" in policy and "frame-ancestors 'none'" in policy
    assert "script-src 'self';" in policy
    assert page.headers["cache-control"] == "no-store"
    assert page.headers["referrer-policy"] == "no-referrer"
    assert not upstream.requests


def test_serves_its_script(hosted: Hosted) -> None:
    async def work() -> None:
        for name in ("common.js", "connect.js", "reserve.js"):
            script = await get(f"/pages/{name}")
            assert script.headers["content-type"].startswith("text/javascript")
            assert script.text == (files("bcn_bicing_mcp") / "page" / name).read_text("utf-8")
        for name in ("page.html", "..%2Fserver.py", "other.js"):
            assert (await get(f"/pages/{name}")).status_code == 404

    hosted.run(work)


def test_connects_uses_and_disconnects(hosted: Hosted) -> None:
    async def work() -> None:
        answer = await ask_token({"code": "alice", "verifier": VERIFIER})
        assert answer.headers["cache-control"] == "no-store"
        token = answer.json()["access_token"]
        session = make_session().model_dump_json()
        assert (await send("GET", token)).json() == {"connected": False}
        assert (await send("PUT", token, content=session)).status_code == 204
        assert (await send("GET", token)).json() == {"connected": True}
        failed, _ = await use(token, "ride_stats")
        assert not failed
        assert (await send("DELETE", token)).status_code == 204

    hosted.run(work)
    assert hosted.login.resources == [f"{PUBLIC}/mcp"]


def test_remembers_the_browser_but_not_an_assistant(hosted: Hosted) -> None:
    async def work() -> None:
        await get("/connect")
        # An assistant can neither connect nor disconnect, nor get the page's cookie.
        body = make_session().model_dump_json()
        for method in ("GET", "PUT", "DELETE"):
            refused = await send(method, make_token(), content=body)
            assert refused.status_code == 403
            assert "set-cookie" not in refused.headers
        page = await send("GET", make_token(client_id="c1"))
        cookie = {"cookie": page.headers["set-cookie"].split(";")[0]}
        session = make_session().model_dump_json()
        assert (await send("PUT", None, headers=cookie, content=session)).status_code == 204
        elsewhere = cookie | {"origin": "https://evil.example"}
        assert (await send("DELETE", None, headers=elsewhere)).status_code == 403
        assert (await send("DELETE", None, headers=cookie)).status_code == 204
        # Disconnecting forgets the browser too.
        assert (await send("GET", None, headers=cookie)).status_code == 401

    hosted.run(work)


def test_says_first_who_may_not_connect(hosted: Hosted) -> None:
    async def work() -> None:
        token = (await ask_token({"code": "stranger", "verifier": VERIFIER})).json()["access_token"]
        refused = await send("GET", token)
        assert refused.status_code == 403
        assert "with this ID: stranger" in refused.json()["error"]
        assert (await send("GET", None)).status_code == 401

    hosted.run(work)


def test_a_sign_in_that_fails(hosted: Hosted, monkeypatch: Any) -> None:
    async def work() -> None:
        assert (await ask_token({"code": "alice"})).status_code == 422
        assert (await ask_token({"code": "x" * 30_000, "verifier": VERIFIER})).status_code == 422

        async def refuse(_: httpx2.Request) -> httpx2.Response:
            return httpx2.Response(400, json={"error": "invalid_grant"})

        await get("/connect")
        monkeypatch.setattr(hosted.login, "handle", refuse)
        refused = await ask_token({"code": "alice", "verifier": VERIFIER})
        assert refused.status_code == 502
        assert "invalid_grant" not in refused.text
        await hosted.redis().flushall()
        assert (await get("/connect")).status_code == 502

    hosted.run(work)


def test_tools_give_the_pages_address(hosted: Hosted) -> None:
    async def work() -> None:
        token = (await ask_token({"code": "alice", "verifier": VERIFIER})).json()["access_token"]
        failed, message = await use(token, "ride_stats")
        assert failed
        assert "SMOU is not connected." in message
        assert f"{PUBLIC}/connect," in message
        assert "Never ask for their SMOU password" in message

    hosted.run(work)


def test_the_page_cannot_be_broken_by_a_value() -> None:
    html = bytes(connect(server="</script><b>", login={}).body).decode()
    assert "</script><b>" not in html
    assert json.loads(html.split('type="application/json">')[1].split("</script>")[0])
