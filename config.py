from pydantic_settings import BaseSettings, SettingsConfigDict
class Settings(BaseSettings):
    app_name: str = "GRAMGRID AI"
    secret_key: str = "unsafe-development-secret-change-me"
    access_token_minutes: int = 45
    database_url: str = "sqlite:///./gramgrid.db"
    cors_origins: str = "http://localhost:5173"
    upload_dir: str = "uploads"
    gemini_api_key: str = ""
    earth_engine_project: str = ""
    earth_engine_service_account_email: str = ""
    earth_engine_service_account_key_path: str = ""
    firms_map_key: str = ""
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")
settings = Settings()
