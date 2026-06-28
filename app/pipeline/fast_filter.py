import re

def is_honeypot(cand):
    """
    Detects impossible profiles (Honeypots).
    e.g. 10 expert skills with 0 years used, or completely mismatched experience dates.
    For simplicity, we check if they have multiple 'expert' skills but 0 'duration_months'.
    """
    expert_zero_duration = 0
    original_data = cand.get("original_data", {})
    for skill in original_data.get("skills", []):
        if skill.get("proficiency") == "expert" and skill.get("duration_months", 0) == 0:
            expert_zero_duration += 1
            
    if expert_zero_duration >= 3:
        return True
        
    return False

def is_ghost(cand):
    """
    Checks if a candidate is essentially unavailable.
    e.g., recruiter_response_rate < 0.1 AND last_active_date > 180 days ago
    For this hackathon dataset, we can just penalize them in scoring, but if they are
    EXTREME ghosts, we filter them. Let's just return False here and handle ghosts in scoring.
    """
    signals = cand.get("signals", {})
    if signals.get("recruiter_response_rate", 1.0) < 0.05 and not signals.get("open_to_work_flag", True):
        return True
    return False

def fast_heuristic_score(cand):
    """
    Computes a fast, CPU-friendly heuristic score based on keywords and experience
    to rank the 100k candidates down to the Top 1000.
    """
    score = 0.0
    
    # 1. Experience Check (JD wants 5-9 years, we allow 4-12)
    exp = cand.get("years_experience", 0)
    if 4 <= exp <= 12:
        score += 20
    elif 3 <= exp < 4 or 12 < exp <= 15:
        score += 10
        
    # 2. Keyword Check (AI, NLP, VectorDBs, etc.)
    text = cand.get("raw_text", "").lower()
    
    # High signal keywords for this specific JD
    ai_keywords = ['embedding', 'retrieval', 'llm', 'fine-tuning', 'lora', 'nlp', 'ranking']
    vector_db_keywords = ['pinecone', 'weaviate', 'qdrant', 'milvus', 'faiss', 'elasticsearch', 'opensearch']
    eval_keywords = ['ndcg', 'mrr', 'map', 'a/b test']
    
    # We use simple string counting for speed
    ai_hits = sum(1 for kw in ai_keywords if kw in text)
    vdb_hits = sum(1 for kw in vector_db_keywords if kw in text)
    eval_hits = sum(1 for kw in eval_keywords if kw in text)
    
    score += (ai_hits * 5)
    score += (vdb_hits * 10) # JD emphasizes Vector DBs strongly
    score += (eval_hits * 8)
    
    # 3. Penalize pure consulting / research without product experience (as requested)
    # The JD mentions TCS, Infosys, Wipro, Accenture, Cognizant, Capgemini
    consulting = ['tcs', 'infosys', 'wipro', 'accenture', 'cognizant', 'capgemini']
    consulting_hits = sum(1 for kw in consulting if kw in text)
    
    # We penalize them but don't outright reject, as they might have product experience too
    if consulting_hits > 0:
        score -= (consulting_hits * 5)
        
    # Reward product/startup indicators
    if "product" in text or "startup" in text:
        score += 5
        
    return score

def filter_top_k(candidates_iterator, k=1000):
    """
    Streams through the iterator of 100k candidates, scores them using fast heuristics,
    and returns the top K to be embedded.
    """
    scored = []
    
    for cand in candidates_iterator:
        if is_honeypot(cand):
            continue
        if is_ghost(cand):
            continue
            
        h_score = fast_heuristic_score(cand)
        scored.append((h_score, cand))
        
    # Sort descending by heuristic score
    scored.sort(key=lambda x: x[0], reverse=True)
    
    # Return top K candidates (just the dicts)
    return [c[1] for c in scored[:k]]
