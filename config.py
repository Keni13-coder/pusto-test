import sys, os

from pydantic_settings import BaseSettings, SettingsConfigDict
from pydantic import Field
from loguru import logger


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra='ignore')
    postgres_url: str = Field(default="postgresql+asyncpg://postgres:postgres@localhost:5432/pusto")
    MODE: str = Field(default="test")
    
def init_logger():     
    logger.add(
        sink=sys.stdout,
        level="DEBUG",
        format="{time:YYYY-MM-DD HH:mm:ss} | {level} | {name}:{function}:{line} - {message}",
        )
        
    logger.add(
        sink=os.path.join("logs", "app_{time:YYYY-MM-DD}.log"),
        rotation="1 day",
        retention="7 days",
        level="INFO",
        format="{time:YYYY-MM-DD HH:mm:ss} | {level} | {name}:{function}:{line} - {message}",
    )

    logger.add(
        sink=os.path.join("logs", "errors_{time:YYYY-MM-DD}.log"),
        level="ERROR",
        format="{time:YYYY-MM-DD HH:mm:ss} | {level} | {name}:{function}:{line} - {message}",
        rotation="1 day"
    )
    
settings = Settings()
init_logger()
