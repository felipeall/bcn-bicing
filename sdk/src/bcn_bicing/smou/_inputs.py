"""What callers can pass to the SMOU methods, and the checks on it."""

from datetime import UTC
from typing import Any, Literal

from pydantic import AwareDatetime, BaseModel, ConfigDict, Field, NonNegativeInt, SecretStr

ServiceName = Literal["agilpark", "apparkb", "endolla"]


class ServicePath(BaseModel):
    """Checked because it becomes part of the address."""

    service: ServiceName


class ServiceId(BaseModel):
    service_id: NonNegativeInt


class PredictionQuery(BaseModel):
    at: AwareDatetime

    def params(self) -> dict[str, str]:
        # SMOU answers 500 to any offset, even "+00:00". Only "Z" works.
        return {"timestamp": self.at.astimezone(UTC).strftime("%Y-%m-%dT%H:%M:%SZ")}


class PasswordGrant(BaseModel):
    model_config = ConfigDict(hide_input_in_errors=True)

    username: str = Field(min_length=1)
    password: SecretStr = Field(min_length=1)

    def form(self) -> dict[str, Any]:
        return {"username": self.username, "password": self.password.get_secret_value()}


class RefreshGrant(BaseModel):
    model_config = ConfigDict(hide_input_in_errors=True)

    refresh_token: SecretStr = Field(min_length=1)

    def form(self) -> dict[str, Any]:
        return {"refresh_token": self.refresh_token.get_secret_value()}
