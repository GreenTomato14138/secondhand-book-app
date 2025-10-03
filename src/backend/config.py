import os
from dotenv import load_dotenv

# Load environment variables from .env file (only in development)
load_dotenv()

class Config:
    """Base configuration class with common settings"""
    # Server settings
    HOST = os.getenv("HOST", "0.0.0.0")
    PORT = int(os.getenv("PORT", 5000))
    
    # MongoDB configuration
    MONGO_URI = os.getenv("MONGO_URI")
    
    # JWT configuration
    JWT_SECRET_KEY = os.getenv("JWT_SECRET_KEY")
    
    # Common flags
    DEBUG = False
    TESTING = False

class DevelopmentConfig(Config):
    """Development environment configuration (local development)"""
    DEBUG = True
    # Use development-specific MongoDB instance
    MONGO_URI = os.getenv("MONGO_URI_DEV", "mongodb://localhost:27017/secondhand_book_dev")
    # Use development JWT secret (weaker for local testing)
    JWT_SECRET_KEY = os.getenv("JWT_SECRET_DEV", "dev-secret-key-change-in-production")

class ProductionConfig(Config):
    """Production environment configuration (live deployment)"""
    # Use production MongoDB instance (from environment variable)
    MONGO_URI = os.getenv("MONGO_URI_PROD")
    # Use strong production JWT secret (from secure environment variable)
    JWT_SECRET_KEY = os.getenv("JWT_SECRET_PROD")

def get_config():
    """Get appropriate configuration based on environment"""
    env = os.getenv("FLASK_ENV", "development")
    if env == "production":
        return ProductionConfig()
    # Default to development configuration
    return DevelopmentConfig()
