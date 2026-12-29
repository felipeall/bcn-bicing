"""Stations of AMBici, the metropolitan bikes."""

from pydantic import Field

from ._base import _Layer


class AmbiciStation(_Layer):
    """A station of AMBici, the bikes of Barcelona's metropolitan area. Not Bicing."""

    name: str | None = Field(default=None, validation_alias="NAME")
    short_name: str | None = Field(default=None, validation_alias="SHORT_NAME")
    rental_uri_android: str | None = Field(default=None, validation_alias="RENTAL_URI_ANDROID")
    rental_uri_ios: str | None = Field(default=None, validation_alias="RENTAL_URI_IOS")
