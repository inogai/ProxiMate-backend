from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """Application settings"""
    
    # Application
    app_name: str = "ProxiMate API"
    app_version: str = "1.0.0"
    debug: bool = False
    
    # Database
    database_url: str = "sqlite:///./proximate.db"
    
    # CORS
    cors_origins: list[str] = ["*"]
    
    # File Upload
    upload_dir: str = "uploads"
    max_file_size: int = 10 * 1024 * 1024  # 10MB
    
    # Logging
    log_level: str = "INFO"
    log_file: str | None = None
    
    model_config = {
        "env_file": ".env",
        "case_sensitive": False
    }


# Create settings instance
settings = Settings()
