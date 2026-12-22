from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
    )

    openweather_api_key: str
    openweather_base_url: str = "https://api.openweathermap.org/data/2.5"
    default_units: str = "metric"
    # Transport: "stdio" for local MCP clients, "http" for streamable HTTP.
    mcp_transport: str = "stdio"
    mcp_host: str = "127.0.0.1"
    mcp_port: int = 8000
    # Response cache. Set cache_ttl_seconds to 0 to disable caching.
    cache_ttl_seconds: float = 600
    cache_max_entries: int = 256


settings = Settings()
