import os
from pydantic import BaseSettings
from typing import Optional
from pathlib import Path

class Settings(BaseSettings):
    # Application
    APP_NAME: str = "SBOM Platform"
    APP_VERSION: str = "1.0.0"
    
    # Security
    SECRET_KEY: str = "your-secret-key-change-in-production"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60 * 24
    
    # Database
    DATABASE_URL: str = "postgresql://sbomuser:sbompass@localhost/sbomdb"
    
    # External APIs
    NVD_API_URL: str = "https://services.nvd.nist.gov/rest/json/cves/2.0"
    OPENCTI_URL: str = "http://localhost:8080"
    OPENCTI_TOKEN: str = "changeme"
    
    # Tools
    SYFT_PATH: str = "/usr/local/bin/syft"
    GRYPE_PATH: str = "/usr/local/bin/grype"
    TRIVY_PATH: str = "/snap/bin/trivy"
    
    # Paths
    BASE_DIR: Path = Path(__file__).resolve().parent.parent.parent
    UPLOAD_DIR: Path = BASE_DIR / "uploads"
    POLICIES_DIR: Path = BASE_DIR / "policies"
    LOG_LEVEL: str = "INFO"
    
    # Redis
    REDIS_URL: str = "redis://localhost:6379/0"
    
    class Config:
        env_file = ".env"

settings = Settings()

# Create directories if they don't exist
settings.UPLOAD_DIR.mkdir(exist_ok=True)
settings.POLICIES_DIR.mkdir(exist_ok=True)
