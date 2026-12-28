
from typing import Literal

from pydantic import SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):

    model_config = SettingsConfigDict(
        env_prefix="TEST_",
        case_sensitive=False,
        extra="ignore",
    )

    api_token: SecretStr

    db_username: str

    db_password: SecretStr

    env: Literal["dev", "test", "staging"] = "test"

    module: str = "all"

    mark: str = ""

    generate_allure: bool = True

    @property
    def base_url(self) -> str:

        urls = {
            "dev": "https://dev-api.example.com",
            "test": "https://test-api.example.com",
            "staging": "https://staging-api.example.com",
        }

        return urls[self.env]


settings = Settings()
