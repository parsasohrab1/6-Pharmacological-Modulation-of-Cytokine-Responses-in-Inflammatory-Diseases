from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    database_url: str = "sqlite:///./pharmacytosim.db"
    redis_url: str | None = None
    neo4j_uri: str | None = None
    neo4j_user: str = "neo4j"
    neo4j_password: str = "pharmacytosim-graph"
    llm_base_url: str | None = None
    llm_api_key: str | None = None
    llm_model: str = "gpt-4o-mini"
    dev_api_key: str = "pcs_demo_dev"
    bootstrap_examples: bool = True
    cors_origins: str = "http://localhost:3006,http://127.0.0.1:3006,http://localhost:3000,http://127.0.0.1:3000"
    pcs_queue: str = "inline"

    def model_post_init(self, __context) -> None:
        for name in ("redis_url", "neo4j_uri", "llm_api_key", "llm_base_url"):
            if getattr(self, name) == "":
                setattr(self, name, None)


def load_settings() -> Settings:
    return Settings()
