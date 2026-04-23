# config.py
import os
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

class Config:
    """Configuration class for the financing chatbot"""
    
    # OpenAI API Configuration
    OPENAI_API_KEY = os.getenv('OPENAI_API_KEY')
    
    # GPT Model Configuration
    GPT_MODEL = os.getenv('GPT_MODEL', 'gpt-3.5-turbo')
    GPT_TEMPERATURE = float(os.getenv('GPT_TEMPERATURE', '0.7'))
    
    # Application Settings
    MAX_CONVERSATION_HISTORY = int(os.getenv('MAX_CONVERSATION_HISTORY', '20'))

def validate_config():
    """Validate all required configuration"""
    if not Config.OPENAI_API_KEY:
        raise ValueError("❌ OPENAI_API_KEY not found in environment variables. "
                        "Please check your .env file")
    
    print("✅ Configuration loaded successfully!")
    return True

# Validate configuration when module is imported
try:
    validate_config()
except ValueError as e:
    print(e)
    exit(1)