import os

# Base Directories
PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
DATA_DIR = os.path.join(PROJECT_ROOT, "data")
MEMORY_DIR = os.path.join(PROJECT_ROOT, "memory")

# Memory Files
SESSION_FILE = os.path.join(MEMORY_DIR, "current_session.json")
COMPRESSED_FILE = os.path.join(MEMORY_DIR, "compressed_memory.json")
METRICS_FILE = os.path.join(MEMORY_DIR, "metrics.json")

# Knowledge Base Paths
KB_DIR = os.path.join(DATA_DIR, "knowledge_base")
MY_NOTES_DIR = os.path.join(KB_DIR, "my_notes")
INTERVIEW_POOL_DIR = os.path.join(KB_DIR, "interview_pool")
VECTOR_CACHE_FILE = os.path.join(KB_DIR, "vector_cache.json")

# Temporary Files
TEMP_AUDIO_PATH = os.path.join(PROJECT_ROOT, "temp.wav")
TEMP_TTS_PATH = os.path.join(PROJECT_ROOT, "response.mp3")

def init_dirs():
    os.makedirs(MEMORY_DIR, exist_ok=True)
    os.makedirs(MY_NOTES_DIR, exist_ok=True)
    os.makedirs(INTERVIEW_POOL_DIR, exist_ok=True)
