from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    PIXEL_WIDTH: int = 50
    GRID_WIDTH: int = PIXEL_WIDTH * 10

settings = Settings()