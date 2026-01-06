from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    PROJECT_NAME: str = "FastAPI Ollama Summarizer"
    API_V1_STR: str = "/api/v1"
    
    # Ollama Settings
    OLLAMA_BASE_URL: str = "http://134.195.41.32:11434"
    OLLAMA_MODEL: str = "qwen3:4b"
    
    # Processing Settings
    CHUNK_SIZE_TOKENS: int = 2000  # Adjust based on Gemma context window
    MAX_CONCURRENCY: int = 4  # Limit parallel Ollama requests
    
    class Config:
        env_file = ".env"

settings = Settings()
