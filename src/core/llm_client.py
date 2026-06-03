from google import genai
from .config import GEMINI_API_KEY
from .logger import logger

# Singleton instance of the Gemini Client
gemini_client = None

if GEMINI_API_KEY:
    try:
        gemini_client = genai.Client(api_key=GEMINI_API_KEY)
        logger.info("Gemini client initialized successfully.")
    except Exception as e:
        logger.error(f"Failed to initialize Gemini client: {e}")
else:
    logger.warning("GEMINI_API_KEY is missing. Gemini client will be unavailable.")
