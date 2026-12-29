"""What the feeds of every GBFS version have in common, and how to read them."""

from collections.abc import Callable
from typing import Any, Literal, cast

from pydantic import TypeAdapter, create_model

from .._http import Request, parser
from .models import FeedLink

type Language = Literal["ca", "en", "es", "fr", "nl"]


_language = TypeAdapter[str](Literal["ca", "en", "es", "fr", "nl"])


def reader[T](type_: type[T], source: str, key: str = "") -> Callable[[bytes], T]:
    """Read what a feed holds under "data", or under a key inside it, such as "stations"."""
    # Mypy cannot follow models that are made while running, so this part is untyped.
    make: Any = create_model
    inside = make("Data", **{key: (type_, ...)}) if key else type_
    parse: Any = parser(make("Feed", data=(inside, ...)), source, personal=False)

    def read(body: bytes) -> T:
        data = parse(body).data
        return cast(T, getattr(data, key) if key else data)

    return read


def feed[T](
    base: str, feed: str, version: str, type_: type[T], key: str = ""
) -> Callable[[str], Request[T]]:
    """Describe a feed that exists once per language."""
    read = reader(type_, f"the GBFS {version} {feed} feed", key)
    return lambda language: Request(f"{base}/{_language.validate_python(language)}/{feed}", read)


def feed_index(url: str, version: str) -> Callable[[str], Request[list[FeedLink]]]:
    """Describe the list of feeds, which holds every language but is read for one."""

    def feeds(language: str) -> Request[list[FeedLink]]:
        links: Any = create_model("Links", feeds=(list[FeedLink], ...))
        read = reader(links, f"the GBFS {version} index", _language.validate_python(language))
        return Request(url, lambda body: cast(Any, read(body)).feeds)

    return feeds
