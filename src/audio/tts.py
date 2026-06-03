import os
import asyncio
import edge_tts
import pygame
from ..core.logger import logger
from ..core.constants import TTS_VOICE
from ..core.paths import TEMP_TTS_PATH

async def synthesize_audio(text: str) -> str:
    """
    Synthesize text to an mp3 file using edge-tts and return the file path.
    """
    if not text:
        return None
    
    communicate = edge_tts.Communicate(text, TTS_VOICE)
    await communicate.save(TEMP_TTS_PATH)
    return TEMP_TTS_PATH

async def play_audio(text: str, console) -> None:
    """
    Synthesize and stream-play the provided text using edge-tts.
    """
    if not text:
        return

    console.print("[cyan]Synthesizing speech...[/cyan]")
    audio_path = await synthesize_audio(text)
    
    console.print("[cyan]Playing audio...[/cyan]")
    pygame.mixer.init()
    pygame.mixer.music.load(audio_path)
    pygame.mixer.music.play()
    
    while pygame.mixer.music.get_busy():
        await asyncio.sleep(0.1)
        
    pygame.mixer.quit()
    
    if os.path.exists(audio_path):
        os.remove(audio_path)
