from datetime import timedelta

from pydantic import SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env", env_ignore_empty=True, extra="ignore", hide_input_in_errors=True
    )

    PROJECT_NAME: str = "bcn-bicing-api"
    API_V1_STR: str = "/api/v1"

    STATUS_FRESH_FOR: timedelta = timedelta(seconds=30)
    INFORMATION_FRESH_FOR: timedelta = timedelta(minutes=10)
    # How long to keep serving the last good data while Bicing is failing.
    SERVE_OLD_FOR: timedelta = timedelta(hours=1)
    # How long to wait after a failed request before trying Bicing again.
    RETRY_AFTER: timedelta = timedelta(seconds=10)

    # The official app's key for Bicing's account API. The private routes exist only when it is set.
    BICING_API_KEY: SecretStr = SecretStr("")
    # How long to reuse a sign-in at SMOU, if its token lasts that long.
    REUSE_SIGN_IN_FOR: timedelta = timedelta(hours=1)
    DEVICE: str = "i-iPhone14,5"
    SMOU_URL: str = "https://api.bsmsa.eu/ext/srvl/bsm/maas/app/v5"
    BICING_URL: str = "https://barcelona.publicbikesystem.net/customer/v3"

    @property
    def has_private_routes(self) -> bool:
        return bool(self.BICING_API_KEY.get_secret_value())


settings = Settings()
