from __future__ import annotations

from pathlib import Path

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


BACKEND_DIR = Path(__file__).resolve().parents[2]
ROOT_DIR = BACKEND_DIR.parent
TRADINGAGENTS_DIR = ROOT_DIR / "TradingAgents"


class AppSettings(BaseSettings):
    project_dir: Path = BACKEND_DIR
    mysql_host: str = Field(default="127.0.0.1", alias="MYSQL_HOST")
    mysql_port: int = Field(default=3306, alias="MYSQL_PORT")
    mysql_user: str = Field(default="root", alias="MYSQL_USER")
    mysql_password: str = Field(default="root", alias="MYSQL_PASSWORD")
    mysql_database: str = Field(default="my_trading_agents", alias="MYSQL_DATABASE")
    redis_host: str = Field(default="127.0.0.1", alias="REDIS_HOST")
    redis_port: int = Field(default=6379, alias="REDIS_PORT")
    redis_db: int = Field(default=0, alias="REDIS_DB")
    frontend_origin: str = Field(
        default="http://localhost:3000,http://127.0.0.1:3000",
        alias="FRONTEND_ORIGIN",
    )

    analysis_engine_mode: str = Field(default="auto", alias="ANALYSIS_ENGINE_MODE")
    tradingagents_llm_provider: str = Field(default="openai", alias="TRADINGAGENTS_LLM_PROVIDER")
    tradingagents_backend_url: str = Field(default="https://api.openai.com/v1", alias="TRADINGAGENTS_BACKEND_URL")
    tradingagents_deep_think_llm: str = Field(default="gpt-5.2", alias="TRADINGAGENTS_DEEP_THINK_LLM")
    tradingagents_quick_think_llm: str = Field(default="gpt-5-mini", alias="TRADINGAGENTS_QUICK_THINK_LLM")
    tradingagents_max_debate_rounds: int = Field(default=1, alias="TRADINGAGENTS_MAX_DEBATE_ROUNDS")
    tradingagents_max_risk_discuss_rounds: int = Field(default=1, alias="TRADINGAGENTS_MAX_RISK_DISCUSS_ROUNDS")
    tradingagents_selected_analysts: str = Field(
        default="market,social,news,fundamentals",
        alias="TRADINGAGENTS_SELECTED_ANALYSTS",
    )
    tradingagents_openai_reasoning_effort: str | None = Field(default=None, alias="TRADINGAGENTS_OPENAI_REASONING_EFFORT")
    tradingagents_google_thinking_level: str | None = Field(default=None, alias="TRADINGAGENTS_GOOGLE_THINKING_LEVEL")
    tradingagents_anthropic_effort: str | None = Field(default=None, alias="TRADINGAGENTS_ANTHROPIC_EFFORT")

    openai_api_key: str | None = Field(default=None, alias="OPENAI_API_KEY")
    deepseek_api_key: str | None = Field(default=None, alias="DEEPSEEK_API_KEY")
    anthropic_api_key: str | None = Field(default=None, alias="ANTHROPIC_API_KEY")
    google_api_key: str | None = Field(default=None, alias="GOOGLE_API_KEY")
    xai_api_key: str | None = Field(default=None, alias="XAI_API_KEY")
    openrouter_api_key: str | None = Field(default=None, alias="OPENROUTER_API_KEY")
    alpha_vantage_api_key: str | None = Field(default=None, alias="ALPHA_VANTAGE_API_KEY")

    model_config = SettingsConfigDict(
        env_file=BACKEND_DIR / ".env",
        env_file_encoding="utf-8",
        populate_by_name=True,
        extra="ignore",
    )

    @property
    def database_url(self) -> str:
        return (
            f"mysql+pymysql://{self.mysql_user}:{self.mysql_password}@{self.mysql_host}:{self.mysql_port}/"
            f"{self.mysql_database}?charset=utf8mb4"
        )

    @property
    def redis_url(self) -> str:
        return f"redis://{self.redis_host}:{self.redis_port}/{self.redis_db}"

    @property
    def cors_origins(self) -> list[str]:
        return [origin.strip() for origin in self.frontend_origin.split(",") if origin.strip()]

    @property
    def env_file_path(self) -> Path:
        return BACKEND_DIR / ".env"

    @property
    def tradingagents_selected_analyst_list(self) -> list[str]:
        return [item.strip() for item in self.tradingagents_selected_analysts.split(",") if item.strip()]


settings = AppSettings()

