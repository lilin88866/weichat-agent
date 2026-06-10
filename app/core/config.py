from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = "wechat-ai-article-agent"
    app_env: str = "local"
    mongodb_uri: str = "mongodb://localhost:27017"
    mongodb_db_name: str = "fastapi_demo"
    qwen_api_key: str = ""
    qwen_base_url: str = "https://dashscope.aliyuncs.com/compatible-mode/v1"
    qwen_model: str = "qwen-max"
    openai_api_key: str = ""
    openai_embedding_model: str = "text-embedding-3-small"
    content_fetch_proxy: str = ""
    model_debug: bool = False
    model_debug_log_dir: str = "logs/model_debug"
    wechat_account_name: str = "李林3229"

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )


@lru_cache
def get_settings() -> Settings:
    return Settings()
