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
    PINECONE_CLOUD: str = "aws"
    PINECONE_REGION: str = "us-east-1"
    OLLAMA_BASE_URL: str = "http://localhost:11434"
    OLLAMA_CHAT_MODEL: str = "llama3.1:8b"
    OLLAMA_EMBED_MODEL: str = "nomic-embed-text"
    OLLAMA_TIMEOUT: float = 120.0
    EMBED_DIM: int = 768
    DATABASE_URL: str = "sqlite:///./deepcare.db"
    JWT_SECRET: str = ""
    NCBI_API_KEY: str = ""


@lru_cache
def get_settings() -> Settings:
    return Settings()
