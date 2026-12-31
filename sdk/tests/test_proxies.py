"""Proxy settings that httpx cannot read, as in some assistants' sandboxes."""

import asyncio
import socket
import threading

import httpx
import pytest

from bcn_bicing import AsyncBicingClient, BicingClient, BicingUnavailableError

IPV6 = ["localhost,[::1]", "::1/128", "fd00::/8", "10.0.0.0/8, [::1]:80 ,"]


@pytest.fixture(autouse=True)
def no_settings(monkeypatch: pytest.MonkeyPatch) -> None:
    for name in ("HTTP_PROXY", "HTTPS_PROXY", "ALL_PROXY", "NO_PROXY"):
        monkeypatch.delenv(name, raising=False)
        monkeypatch.delenv(name.lower(), raising=False)


@pytest.mark.parametrize("no_proxy", IPV6)
def test_httpx_still_needs_this(monkeypatch: pytest.MonkeyPatch, no_proxy: str) -> None:
    """If this fails, httpx has fixed it and our own reading of the settings can go."""
    monkeypatch.setenv("NO_PROXY", no_proxy)
    with pytest.raises(httpx.InvalidURL):
        httpx.Client()


@pytest.mark.parametrize("no_proxy", IPV6)
def test_still_goes_through_the_proxy(monkeypatch: pytest.MonkeyPatch, no_proxy: str) -> None:
    asked: list[bytes] = []
    with socket.create_server(("127.0.0.1", 0)) as proxy:

        def answer() -> None:
            for _ in range(2):
                connection, _ = proxy.accept()
                with connection:
                    asked.append(connection.recv(1000).split(b"\r\n")[0])
                    connection.sendall(b"HTTP/1.1 403 Forbidden\r\ncontent-length: 0\r\n\r\n")

        thread = threading.Thread(target=answer, daemon=True)
        thread.start()
        monkeypatch.setenv("HTTPS_PROXY", f"127.0.0.1:{proxy.getsockname()[1]}")
        monkeypatch.setenv("NO_PROXY", no_proxy)
        with BicingClient() as client, pytest.raises(BicingUnavailableError):
            client.gbfs.v3.station_status()

        async def ask() -> None:
            async with AsyncBicingClient() as other:
                await other.gbfs.v3.station_status()

        with pytest.raises(BicingUnavailableError):
            asyncio.run(ask())
        thread.join(5)
    assert len(asked) == 2
    assert all(line.startswith(b"CONNECT ") for line in asked)


@pytest.mark.parametrize(
    ("no_proxy", "direct"),
    [("[::1],example.com", True), ("[::1],*", True), ("[::1],other.com", False)],
)
def test_keeps_the_other_entries(
    monkeypatch: pytest.MonkeyPatch, no_proxy: str, direct: bool
) -> None:
    monkeypatch.setenv("HTTPS_PROXY", "http://127.0.0.1:9")
    monkeypatch.setenv("NO_PROXY", no_proxy)
    with BicingClient() as client:
        http = client._http._http
        used = http._transport_for_url(httpx.URL("https://www.example.com"))
        assert (used is http._transport) is direct
