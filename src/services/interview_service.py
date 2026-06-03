import os
import asyncio
from ..core.logger import logger
from ..core.paths import SESSION_FILE, COMPRESSED_FILE
from ..core.storage import read_json, file_lock
from ..rag.vector_cache import update_vector_cache
from ..rag.retriever import retrieve_context
from ..llm.interviewer import Interviewer
from ..memory.manager import MemoryManager

class InterviewService:
    def __init__(self):
        self.interviewer = Interviewer()
        self.memory_manager = MemoryManager()
        self.vector_cache = {}

    async def process_audio(self, audio_path: str) -> dict:
        """
        Core pipeline logic decoupled from UI and recording.
        """
        # 1. Prepare Context
        async with file_lock:
            session_data = await read_json(SESSION_FILE, [])
            compressed_data = await read_json(COMPRESSED_FILE, {})
        
        latest_question = ""
        if session_data:
            latest_question = session_data[-1].get("assistant_asked", "")
            
        retrieved_chunks = await retrieve_context(latest_question, self.vector_cache, top_k=2)
        context_text = "\n\n".join(retrieved_chunks) if retrieved_chunks else "No specific technical context found."
        
        # 2. Chat with Gemini
        response_data = await self.interviewer.chat(
            audio_path, 
            compressed_data, 
            session_data, 
            context_text
        )
        
        # 3. Update Memory (Background)
        asyncio.create_task(self.memory_manager.update_memory_background(response_data))
        
        return response_data

    async def _init_vector_cache(self):
        if not self.vector_cache:
            self.vector_cache = await update_vector_cache()
