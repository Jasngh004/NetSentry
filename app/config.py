import os
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    database_url: str = os.getenv("DATABASE_URL", "sqlite:///./netsentry.db")
    redis_url: str = os.getenv("REDIS_URL", "redis://localhost:6379/0")
    device_mode: str = os.getenv("DEVICE_MODE", "mock")  # "mock" or "netmiko"
    auto_remediate: bool = os.getenv("AUTO_REMEDIATE", "true").lower() == "true"
    inventory_path: str = os.getenv(
        "INVENTORY_PATH",
        os.path.join(os.path.dirname(__file__), "inventory", "devices.yaml"),
    )

    class Config:
        env_file = ".env"


settings = Settings()
