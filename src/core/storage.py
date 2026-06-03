import asyncio
import json
import os
from typing import Any

# Global lock to prevent race conditions during file I/O
file_lock = asyncio.Lock()

async def read_json(filepath: str, default: Any) -> Any:
    def _read():
        if not os.path.exists(filepath):
            return default
        try:
            with open(filepath, 'r', encoding='utf-8') as f:
                return json.load(f)
        except Exception:
            return default
    return await asyncio.to_thread(_read)

async def write_json(filepath: str, data: Any):
    def _write():
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
    return await asyncio.to_thread(_write)
