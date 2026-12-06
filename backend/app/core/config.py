from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    drivername: str
    password: str
    port: int
    host: str   
    database: str
    username: str
    access_key: str
    refresh_key: str

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
    )


settings = Settings()