import functools
from app.ai.registry import ModelRegistry

@functools.lru_cache(maxsize=10000)
def get_embedding(text, model_name="all-MiniLM-L6-v2"):
    model = ModelRegistry.get_sentence_transformer(model_name)
    return model.encode(text)

def compute_similarity(emb1, emb2):
    import numpy as np
    from sklearn.metrics.pairwise import cosine_similarity
    return cosine_similarity([emb1], [emb2])[0][0]
