from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file="samsung.env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    PINECONE_API_KEY: str = ""
    PINECONE_INDEX_NAME: str = "medical-rag"
    OLLAMA_BASE_URL: str = "http://localhost:11434"
    DATABASE_URL: str = "sqlite:///./deepcare.db"
    JWT_SECRET: str = ""
    NCBI_API_KEY: str = ""


@lru_cache
def get_settings() -> Settings:
    return Settings()
