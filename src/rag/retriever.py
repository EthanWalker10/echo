import numpy as np
from typing import List

def cosine_similarity(v1: List[float], v2: List[float]) -> float:
    v1_np = np.array(v1)
    v2_np = np.array(v2)
    dot_product = np.dot(v1_np, v2_np)
    norm_v1 = np.linalg.norm(v1_np)
    norm_v2 = np.linalg.norm(v2_np)
    return float(dot_product / (norm_v1 * norm_v2)) if norm_v1 > 0 and norm_v2 > 0 else 0.0

async def retrieve_context(query: str, vector_cache: dict, top_k: int = 3) -> List[str]:
    """
    Semantic Retrieval Router: Calculate Cosine Similarity between query vector 
    and all cached vector embeddings. Extract Top K chunks.
    """
    from .embedding import get_embedding
    
    if not query or not vector_cache:
        return []
    
    query_emb = await get_embedding(query)
    if not query_emb:
        return []
        
    results = []
    for file_path, file_data in vector_cache.items():
        for chunk_data in file_data.get("chunks", []):
            chunk_text = chunk_data.get("text")
            chunk_emb = chunk_data.get("embedding")
            if chunk_text and chunk_emb:
                sim = cosine_similarity(query_emb, chunk_emb)
                results.append((sim, chunk_text))
                
    results.sort(key=lambda x: x[0], reverse=True)
    return [text for sim, text in results[:top_k]]
