
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application configuration settings."""

    openai_api_key: str | None = None
    groq_api_key: str | None = None

    embedding_model: str = "BAAI/bge-small-en-v1.5"

    qdrant_path: str = "./qdrant_db"

    # Vector database configuration
    vector_db: str = "qdrant"

    # Weaviate Cloud credentials
    weaviate_url: str | None = None
    weaviate_api_key: str | None = None

    app_env: str = "development"

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )


settings = Settings()
