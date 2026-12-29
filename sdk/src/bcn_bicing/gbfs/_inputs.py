"""What callers can pass to the GBFS methods."""

from typing import Literal

from pydantic import BaseModel

Language = Literal["ca", "en", "es", "fr", "nl"]


class LanguagePath(BaseModel):
    """Checked because it becomes part of the address."""

    language: Language
