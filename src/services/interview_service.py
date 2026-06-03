import os
import asyncio
from ..core.logger import logger
from ..core.paths import SESSION_FILE, COMPRESSED_FILE
from ..core.storage import read_json, file_lock
from ..audio.recorder import record_audio
from ..audio.tts import play_audio
from ..rag.vector_cache import update_vector_cache
from ..rag.retriever import retrieve_context
from ..llm.interviewer import Interviewer
from ..memory.manager import MemoryManager
from ..ui.terminal_renderer import TerminalRenderer

class InterviewService:
    def __init__(self):
        self.interviewer = Interviewer()
        self.memory_manager = MemoryManager()
        self.ui = TerminalRenderer()
        self.vector_cache = {}

    async def start(self):
        self.ui.render_welcome()
        
        # Initialize Vector Cache asynchronously in the background
        asyncio.create_task(self._init_vector_cache())
        
        while True:
            try:
                # 1. Record Audio
                audio_path = await record_audio(self.ui.console)
                
                # 2. Prepare Context
                async with file_lock:
                    session_data = await read_json(SESSION_FILE, [])
                    compressed_data = await read_json(COMPRESSED_FILE, {})
                
                latest_question = ""
                if session_data:
                    latest_question = session_data[-1].get("assistant_asked", "")
                    
                retrieved_chunks = await retrieve_context(latest_question, self.vector_cache, top_k=2)
                context_text = "\n\n".join(retrieved_chunks) if retrieved_chunks else "No specific technical context found."
                
                # 3. Chat with Gemini
                response_data = await self.interviewer.chat(
                    audio_path, 
                    compressed_data, 
                    session_data, 
                    context_text
                )
                
                # 4. Render UI
                self.ui.render_ui(response_data)
                
                # 5. Update Memory (Background)
                asyncio.create_task(self.memory_manager.update_memory_background(response_data))
                
                # 6. Play Audio
                await play_audio(response_data.get("next_question", ""), self.ui.console)
                
                # 7. Cleanup
                if os.path.exists(audio_path):
                    os.remove(audio_path)
                    
            except KeyboardInterrupt:
                self.ui.print("\n[bold yellow]Session ended by user. Goodbye![/bold yellow]")
                break
            except Exception as e:
                logger.error(f"An unexpected error occurred in the main loop: {e}")
                self.ui.print(f"[bold red]Error:[/bold red] {e}")
                await asyncio.sleep(1)

    async def _init_vector_cache(self):
        self.vector_cache = await update_vector_cache()
