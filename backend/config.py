from pydantic import field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    MONGO_URL: str
    DATABASE_NAME: str = "cogniva"

    SECRET_KEY: str
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60

    # AI providers. Leave a key empty to disable that provider.
    # LLM_PROVIDER_ORDER decides which provider is tried first.
    LLM_PROVIDER_ORDER: str = "gemini,groq,openrouter"

    GEMINI_API_KEY: str = ""
    GEMINI_MODELS: str = "gemini-2.5-flash,gemini-2.5-flash-lite"

    GROQ_API_KEY: str = ""
    GROQ_MODELS: str = "llama-3.3-70b-versatile,llama-3.1-8b-instant"

    OPENROUTER_API_KEY: str = ""
    OPENROUTER_MODELS: str = ""  # free model ids ending in ":free", comma-separated

    MAX_UPLOAD_MB: int = 10
    MAX_PAGES: int = 300
    CORS_ORIGINS: str = "http://localhost:5173,http://127.0.0.1:5173"

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    @field_validator("SECRET_KEY")
    @classmethod
    def secret_key_must_be_strong(cls, value: str) -> str:
        if len(value) < 32:
            raise ValueError("SECRET_KEY must be at least 32 characters long")
        return value

    @staticmethod
    def _split(value: str) -> list[str]:
        return [item.strip() for item in value.split(",") if item.strip()]

    @property
    def provider_order_list(self) -> list[str]:
        return self._split(self.LLM_PROVIDER_ORDER)

    @property
    def gemini_models_list(self) -> list[str]:
        return self._split(self.GEMINI_MODELS)

    @property
    def groq_models_list(self) -> list[str]:
        return self._split(self.GROQ_MODELS)

    @property
    def openrouter_models_list(self) -> list[str]:
        return self._split(self.OPENROUTER_MODELS)

    @property
    def cors_origins_list(self) -> list[str]:
        return self._split(self.CORS_ORIGINS)


settings = Settings()