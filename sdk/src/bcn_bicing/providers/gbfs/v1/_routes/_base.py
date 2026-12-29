"""Where the routes are."""

from ....._core.request import Request
from ..._inputs import Language, LanguagePath

URL = "https://barcelona.publicbikesystem.net/ube/gbfs/v1"


def feed[T](name: str, language: Language, answer: type[T], inside: tuple[str, ...]) -> Request[T]:
    path = LanguagePath(language=language).model_dump()
    return Request(URL + "/{language}/" + name, answer, path=path, inside=inside)
