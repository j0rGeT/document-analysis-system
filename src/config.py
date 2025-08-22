import os
from pathlib import Path
from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    openai_api_key: str = ""
    deepseek_api_key: str = ""
    deepseek_base_url: str = "https://api.deepseek.com/v1"
    chroma_db_path: str = "./data/chroma_db"
    upload_dir: str = "./data/uploads"
    processed_dir: str = "./data/processed"
    
    host: str = "0.0.0.0"
    port: int = 8000
    debug: bool = True
    
    embedding_model: str = "sentence-transformers/all-MiniLM-L6-v2"
    summarization_model: str = "facebook/bart-large-cnn"
    deepseek_model: str = "deepseek-chat"
    max_chunk_size: int = 1000
    chunk_overlap: int = 200
    
    # DeepSeek analysis settings
    use_deepseek: bool = True
    deepseek_max_tokens: int = 4000
    deepseek_temperature: float = 0.7
    
    class Config:
        env_file = ".env"
        case_sensitive = False

def get_settings() -> Settings:
    return Settings()

def ensure_directories():
    settings = get_settings()
    Path(settings.chroma_db_path).mkdir(parents=True, exist_ok=True)
    Path(settings.upload_dir).mkdir(parents=True, exist_ok=True)
    Path(settings.processed_dir).mkdir(parents=True, exist_ok=True)