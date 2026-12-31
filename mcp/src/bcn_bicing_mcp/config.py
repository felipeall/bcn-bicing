import base64
import binascii

from pydantic import AnyHttpUrl, SecretStr, field_validator
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    # The official app's key, which Bicing's account routes need.
    BICING_API_KEY: SecretStr | None = None

    def api_key(self) -> str | None:
        return self.BICING_API_KEY.get_secret_value() if self.BICING_API_KEY else None


class HostedSettings(Settings):
    # Where people reach the server, without the /mcp at the end.
    PUBLIC_URL: AnyHttpUrl
    # The login service's address for this project.
    AUTHKIT_URL: AnyHttpUrl
    REDIS_URL: SecretStr
    # 32 random bytes in base64. Changing it makes everyone connect again.
    ENCRYPTION_KEY: SecretStr
    # User IDs separated by commas, or * for anyone who signs in. Empty means nobody.
    ALLOWED_USERS: str = ""
    # Off leaves only the tool that needs no account.
    ACCOUNT_TOOLS: bool = True
    # Off lets an assistant reserve without asking the person first.
    CONFIRM_RESERVATIONS: bool = True

    @field_validator("ALLOWED_USERS")
    @classmethod
    def _star_stands_alone(cls, value: str) -> str:
        if "*" in value and value.strip() != "*":
            raise ValueError("use * alone, or a list of user IDs")
        return value

    @field_validator("ENCRYPTION_KEY")
    @classmethod
    def _is_a_key(cls, value: SecretStr) -> SecretStr:
        try:
            size = len(base64.b64decode(value.get_secret_value(), validate=True))
        except binascii.Error:
            size = 0
        if size != 32:
            raise ValueError("must be 32 bytes in base64")
        return value

    def encryption_key(self) -> bytes:
        return base64.b64decode(self.ENCRYPTION_KEY.get_secret_value())
