from pydantic import SecretStr
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    # The official app's key, which Bicing's account routes need.
    BICING_API_KEY: SecretStr | None = None

    def api_key(self) -> str | None:
        return self.BICING_API_KEY.get_secret_value() if self.BICING_API_KEY else None
