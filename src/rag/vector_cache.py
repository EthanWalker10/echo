import os
import glob
from ..core.logger import logger
from ..core.paths import MY_NOTES_DIR, INTERVIEW_POOL_DIR, VECTOR_CACHE_FILE
from ..core.storage import read_json, write_json
from .embedding import get_embedding

async def update_vector_cache():
    """
    Background utility to scan Markdown files, generate semantic vectors,
    and cache them along with raw text chunks.
    """
    cache = await read_json(VECTOR_CACHE_FILE, {})
    
    # Scan both directories
    md_files = []
    for directory in [MY_NOTES_DIR, INTERVIEW_POOL_DIR]:
        md_files.extend(glob.glob(os.path.join(directory, "**", "*.md"), recursive=True))
        
    updated = False
    
    for file_path in md_files:
        try:
            mtime = os.path.getmtime(file_path)
            # Check if file needs updating
            if file_path in cache and cache[file_path].get("mtime") == mtime:
                continue
                
            with open(file_path, "r", encoding="utf-8") as f:
                content = f.read()
                
            # Simple chunking by double newlines or paragraphs
            chunks = [c.strip() for c in content.split("\n\n") if len(c.strip()) > 20]
            if not chunks and content.strip():
                chunks = [content.strip()]
                
            file_cache = {"mtime": mtime, "chunks": []}
            for chunk in chunks:
                emb = await get_embedding(chunk)
                if emb:
                    file_cache["chunks"].append({
                        "text": chunk,
                        "embedding": emb
                    })
            
            cache[file_path] = file_cache
            updated = True
            logger.info(f"Updated vector cache for {file_path}")
        except Exception as e:
            logger.error(f"Error processing {file_path}: {e}")
            
    if updated:
        await write_json(VECTOR_CACHE_FILE, cache)
    return cache
