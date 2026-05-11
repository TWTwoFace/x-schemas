from pathlib import Path

import yaml
from pydantic import BaseModel
from pydantic_settings import BaseSettings, SettingsConfigDict

with open("config.yaml", "r") as f:
    config_dict = yaml.safe_load(f)


class AppConfig(BaseModel):
    HOST: str
    PORT: int


class Settings(BaseSettings):
    PIXEL_WIDTH: int = 50
    GRID_WIDTH: int = PIXEL_WIDTH * 10
    CONFIG: AppConfig = AppConfig(**config_dict)


settings = Settings()

UPLOAD_DIR = Path("uploads")
UPLOAD_DIR.mkdir(exist_ok=True)

OUTPUT_DIR = Path("outputs")
OUTPUT_DIR.mkdir(exist_ok=True)
