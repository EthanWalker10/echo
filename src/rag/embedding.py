import asyncio
from typing import List
from ..core.logger import logger
from ..core.llm_client import gemini_client
from ..core.constants import GEMINI_EMBEDDING_MODEL

async def get_embedding(text: str) -> List[float]:
    if not gemini_client:
        return []
    try:
        response = await asyncio.to_thread(
            gemini_client.models.embed_content,
            model=GEMINI_EMBEDDING_MODEL,
            contents=text
        )
        return response.embeddings[0].values
    except Exception as e:
        logger.error(f"Failed to get embedding: {e}")
        return []
