from datetime import timedelta

from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    PROJECT_NAME: str = "bcn-bicing-api"
    API_V1_STR: str = "/api/v1"

    STATUS_FRESH_FOR: timedelta = timedelta(seconds=30)
    INFORMATION_FRESH_FOR: timedelta = timedelta(minutes=10)
    # How long to keep serving the last good data while Bicing is failing.
    SERVE_OLD_FOR: timedelta = timedelta(hours=1)
    # How long to wait after a failed request before trying Bicing again.
    RETRY_AFTER: timedelta = timedelta(seconds=10)


settings = Settings()
