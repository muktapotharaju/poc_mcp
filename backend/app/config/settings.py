import os
from typing import List
from dotenv import load_dotenv

load_dotenv()

class Settings:
    def __init__(self):
        # Azure AI Search Configuration
        self.azure_search_endpoint = os.getenv("AZURE_SEARCH_ENDPOINT", "")
        self.azure_search_key = os.getenv("AZURE_SEARCH_KEY", "")
        self.azure_search_index = os.getenv("AZURE_SEARCH_INDEX", "")
        
        # MySQL Database Configuration
        self.mysql_host = os.getenv("MYSQL_HOST", "localhost")
        self.mysql_port = int(os.getenv("MYSQL_PORT", "3306"))
        self.mysql_user = os.getenv("MYSQL_USER", "")
        self.mysql_password = os.getenv("MYSQL_PASSWORD", "")
        self.mysql_database = os.getenv("MYSQL_DATABASE", "")
        
        # OpenAI Configuration
        self.openai_api_key = os.getenv("OPENAI_API_KEY", "")
        self.openai_model = os.getenv("OPENAI_MODEL", "gpt-4")
        
        # FastAPI Configuration
        self.secret_key = os.getenv("SECRET_KEY", "your-secret-key-change-this")
        self.debug = os.getenv("DEBUG", "True").lower() == "true"
        self.host = os.getenv("HOST", "0.0.0.0")
        self.port = int(os.getenv("PORT", "8000"))
        
        # CORS Configuration
        origins_str = os.getenv("ALLOWED_ORIGINS", "http://localhost:3000")
        self.allowed_origins = [origin.strip() for origin in origins_str.split(",") if origin.strip()]

settings = Settings()
