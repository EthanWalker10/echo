import asyncio
import json
from typing import Dict, Any
from tenacity import retry, stop_after_attempt, wait_exponential
from ..core.logger import logger
from ..core.llm_client import gemini_client
from ..core.constants import GEMINI_CHAT_MODEL
from .prompts import get_interviewer_prompt
from .schemas import InterviewResponse

class Interviewer:
    def __init__(self):
        if not gemini_client:
            raise ValueError("Gemini client is not initialized. Please check your GEMINI_API_KEY.")
        self.client = gemini_client

    @retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=2, max=10))
    async def chat(self, audio_path: str, compressed_data: dict, session_data: list, context_text: str) -> Dict[str, Any]:
        """
        Upload the .wav file directly to the Gemini Multimodal API.
        Bundles the audio with the Interviewer System Prompt and enforces
        a structured JSON response.
        """
        logger.info("Uploading audio and querying Gemini...")
        
        audio_file = await asyncio.to_thread(self.client.files.upload, file=audio_path)
        
        prompt = get_interviewer_prompt(compressed_data, session_data, context_text)
        
        try:
            response = await asyncio.to_thread(
                self.client.models.generate_content,
                model=GEMINI_CHAT_MODEL,
                contents=[prompt, audio_file],
                config={
                    "response_mime_type": "application/json",
                    "response_schema": InterviewResponse,
                }
            )
            
            result = json.loads(response.text)
            return result
        except Exception as e:
            logger.error(f"Gemini API generation failed: {e}")
            raise
        finally:
            await asyncio.to_thread(self.client.files.delete, name=audio_file.name)
