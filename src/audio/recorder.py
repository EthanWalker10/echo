import asyncio
import numpy as np
import sounddevice as sd
from scipy.io import wavfile
from ..core.logger import logger
from ..core.constants import AUDIO_FS, AUDIO_CHANNELS
from ..core.paths import TEMP_AUDIO_PATH

async def record_audio(console) -> str:
    """
    Listen for the Enter key to start and stop audio recording.
    Records audio using sounddevice and saves it to a temporary .wav file.
    """
    recording = []

    def callback(indata, frames, time, status):
        if status:
            logger.warning(f"Audio status: {status}")
        recording.append(indata.copy())

    console.print("\n[bold cyan]Press Enter to start recording...[/bold cyan]")
    await asyncio.to_thread(input)
    
    console.print("[bold red]Recording... Press Enter to stop.[/bold red]")
    stream = sd.InputStream(samplerate=AUDIO_FS, channels=AUDIO_CHANNELS, callback=callback)
    with stream:
        await asyncio.to_thread(input)
    
    console.print("[bold green]Recording stopped.[/bold green]")
    
    audio_data = np.concatenate(recording, axis=0)
    wavfile.write(TEMP_AUDIO_PATH, AUDIO_FS, audio_data)
    return TEMP_AUDIO_PATH
