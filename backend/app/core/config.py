from pydantic_settings import BaseSettings, SettingsConfigDict
from pydantic import field_validator
from typing import Any

class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    debug: bool
    api_host: str
    api_port: int
    environment: str
    database_url: str
    jwt_secret_key: str
    jwt_algorithm: str
    jwt_expiration_hours: int
    openai_api_key: str
    pinecone_api_key: str
    pinecone_index_name: str
    redis_url: str
    huggingface_api_key: str
    groq_api_key: str

    api_cors_origins: list[str]
    
    @field_validator('api_cors_origins', mode='before')
    @classmethod
    def parse_cors_origins(cls, v: Any) -> list[str]:
        if isinstance(v, str):
            # Split by comma and strip whitespace
            return [origin.strip() for origin in v.split(',') if origin.strip()]
        if isinstance(v, list):
            return v
        return [str(v)]

settings = Settings()