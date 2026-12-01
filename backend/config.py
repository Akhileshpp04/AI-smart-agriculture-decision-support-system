import os

class Config:
    SECRET_KEY = os.getenv("SECRET_KEY", "agrismart-secret-key-2026")
    DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///agrismart.db")
    
    # Real-Time Market Price API Configuration (e.g. Data.gov.in / Agmarknet)
    MARKET_PRICE_API_KEY = os.getenv("MARKET_PRICE_API_KEY", "")
    MARKET_PRICE_API_URL = os.getenv("MARKET_PRICE_API_URL", "https://api.data.gov.in/resource/9ef84268-d588-465a-a308-a864a43d0070")
    
    # Recommendation Weights
    WEIGHT_SUITABILITY = float(os.getenv("WEIGHT_SUITABILITY", "0.60"))
    WEIGHT_MARKET = float(os.getenv("WEIGHT_MARKET", "0.25"))
    WEIGHT_WEATHER = float(os.getenv("WEIGHT_WEATHER", "0.15"))
    
    # Disease Detection Settings
    DISEASE_CONFIDENCE_THRESHOLD = float(os.getenv("DISEASE_CONFIDENCE_THRESHOLD", "0.70"))
    ALLOWED_IMAGE_EXTENSIONS = {'png', 'jpg', 'jpeg', 'webp'}
    MAX_IMAGE_SIZE_MB = 10
    MAX_CONTENT_LENGTH = 10 * 1024 * 1024  # 10 MB limit
    
    # Upload folder for leaf images
    UPLOAD_FOLDER = os.path.join(os.path.dirname(__file__), "uploads")

