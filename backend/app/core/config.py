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
    algorithm: str
    redis_host: str
    redis_port: int
    resend_api: str
    email_from: str

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
    )


settings = Settings()