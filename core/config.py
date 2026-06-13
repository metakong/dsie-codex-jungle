from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8")

    jungle_secret_key: str = ""

    # Primary LLM provider — Google AI Studio (Gemini)
    gemini_api_key: str = ""

    # Fallback LLM provider — Groq
    groq_api_key: str = ""

    pocketbase_url: str = "http://127.0.0.1:8090"
    pocketbase_admin_email: str = ""
    pocketbase_admin_password: str = ""
    port: int = 8000


settings = Settings()
