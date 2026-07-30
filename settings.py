from pydantic_settings import BaseSettings,SettingsConfigDict

class Settings(BaseSettings):
    app_name:str= "校园智能助手 API"
    app_version:str = "0.3.0"
    database_url:str="sqlite:///./campus_agent.db"


    model_config=SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )


settings = Settings()