from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    database_url: str = "postgresql+asyncpg://rag:rag@localhost:5432/rag"

    # Voyage AI handles embeddings — Anthropic doesn't offer an embedding model.
    voyage_api_key: str = ""
    embedding_model: str = "voyage-3.5-lite"
    embedding_dim: int = 1024  # must match EMBEDDING_DIM in models.py and the migration


settings = Settings()