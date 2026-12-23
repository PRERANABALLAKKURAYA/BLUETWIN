from pathlib import Path
from pydantic_settings import BaseSettings, SettingsConfigDict

ROOT = Path(__file__).resolve().parents[2]


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")
    database_url: str = "postgresql+psycopg2://bluetwin:bluetwin@localhost:5432/bluetwin"
    neo4j_uri: str = "bolt://localhost:7687"
    neo4j_user: str = "neo4j"
    neo4j_password: str = "bluetwin-dev"
    qdrant_url: str = "http://localhost:6333"
    qdrant_collection: str = "marine_papers"
    embed_model: str = "sentence-transformers/all-MiniLM-L6-v2"
    anthropic_api_key: str = ""
    llm_model: str = "claude-sonnet-5-5"
    config_dir: Path = ROOT / "config"
    data_dir: Path = ROOT / "data"
    model_dir: Path = ROOT / "models"
    cors_origins: str = "http://localhost:5173,http://localhost:8080"


settings = Settings()
