import os
from dotenv import load_dotenv

load_dotenv()

class Config:
    # MongoDB Configuration
    MONGODB_URI = os.getenv("MONGODB_URI", "mongodb://localhost:27017/")
    DATABASE_NAME = os.getenv("DATABASE_NAME", "netsuite_audit")
    COLLECTION_NAME = os.getenv("COLLECTION_NAME", "audit_logs")
    
    # OpenAI Configuration
    # Gemini (Google) Configuration — fallback to OPENAI_* for backward compatibility
    GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", os.getenv("OPENAI_API_KEY", ""))
    GEMINI_MODEL = os.getenv("GEMINI_MODEL", os.getenv("OPENAI_MODEL", "gpt-4"))
    
    # API Configuration
    API_HOST = os.getenv("API_HOST", "0.0.0.0")
    API_PORT = int(os.getenv("API_PORT", "8000"))
    
    # CORS Configuration
    CORS_ORIGINS = os.getenv("CORS_ORIGINS", "http://localhost:3000,http://localhost:5173").split(",")

config = Config()