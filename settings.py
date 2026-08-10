from pydantic_settings import BaseSettings,SettingsConfigDict

class Settings(BaseSettings):
    app_name:str= "校园智能助手 API"
    app_version:str = "0.3.0"
    database_url:str="sqlite:///./campus_agent.db"

    llm_mode:str = "mock"
    llm_model:str="mock-campus-model"
    embedding_model:str="text-embedding-v3"
    chroma_path: str = "data/chroma"
    chroma_collection_name:str = "campus_knowledge"
    max_retrieval_distance: float = 0.6
    llm_api_key:str=""
    llm_base_url:str=""


    model_config=SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )


settings = Settings()