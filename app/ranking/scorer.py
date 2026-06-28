from app.config.weights import SEMANTIC_WEIGHT, SKILL_WEIGHT, EXPERIENCE_WEIGHT, BEHAVIOR_WEIGHT, CAREER_WEIGHT
from app.feature_engineering.skill_features import compute_skill_overlap
from app.ai.embeddings import get_embedding, compute_similarity

def score_candidate(jd_data, candidate):
    jd_emb = get_embedding(jd_data["raw_text"])
    cand_emb = get_embedding(candidate["raw_text"])
    
    raw_semantic = float(compute_similarity(jd_emb, cand_emb))
    # Typical cosine similarities for domain-matched texts range from 0.3 to 0.7.
    semantic_score = min(1.0, max(0.0, (raw_semantic - 0.15) / 0.55))
    
    skill_score = compute_skill_overlap(jd_data["required_skills"], candidate["skills"])
    
    req_exp = jd_data.get("required_experience", 0)
    cand_exp = candidate.get("years_experience", 0)
    if req_exp > 0:
        if cand_exp < req_exp:
            exp_score = cand_exp / req_exp
        elif req_exp <= cand_exp <= req_exp + 4:
            exp_score = 1.0
        else:
            # Decay for over-seniority (Architect vs Builder)
            decay = (cand_exp - (req_exp + 4)) * 0.05
            exp_score = max(0.5, 1.0 - decay)
    else:
        exp_score = 1.0
    
    # 4. Behavior Score from Redrob Signals
    signals = candidate.get("signals", {})
    if "behavioral_score_fallback" in signals:
        behavior_score = signals["behavioral_score_fallback"]
    else:
        completeness = signals.get("profile_completeness_score", 50) / 100.0
        response_rate = signals.get("recruiter_response_rate", 0.5)
        interview_rate = signals.get("interview_completion_rate", 0.5)
        behavior_score = (completeness * 0.3) + (response_rate * 0.4) + (interview_rate * 0.3)
    
    if signals.get("recruiter_response_rate", 1.0) < 0.2:
        behavior_score *= 0.5
    
    # 5. Career Score (Don't penalize too heavily for succinct resumes)
    career_score = min(1.0, len(candidate.get("career_progression", "")) / 200.0)

    # 6. Radar Metrics Calculation
    raw_text = candidate.get("raw_text", "").lower()
    
    startup_keywords = ['startup', 'founder', 'seed', 'series', 'yc', '0 to 1']
    prod_ml_keywords = ['production', 'deploy', 'mlops', 'latency', 'scale', 'throughput', 'ci/cd']
    search_keywords = ['search', 'retrieval', 'ranking', 'elasticsearch', 'milvus', 'qdrant', 'pinecone', 'weaviate', 'vector']
    consulting_keywords = ['tcs', 'wipro', 'accenture', 'cognizant', 'capgemini', 'infosys', 'deloitte']
    
    startup_hits = sum(1 for k in startup_keywords if k in raw_text)
    prod_ml_hits = sum(1 for k in prod_ml_keywords if k in raw_text)
    search_hits = sum(1 for k in search_keywords if k in raw_text)
    consulting_hits = sum(1 for k in consulting_keywords if k in raw_text)
    
    # Base radar metrics on semantic score so it doesn't show 0 for good candidates
    base_radar = semantic_score * 50
    
    radar_metrics = {
        "startup_fit": min(100, int(base_radar * 0.8 + startup_hits * 30)),
        "production_ml": min(100, int(base_radar + prod_ml_hits * 30)),
        "search_systems": min(100, int(base_radar * 1.2 + search_hits * 25)),
        "enterprise_engineering": min(100, int(base_radar * 0.4 + consulting_hits * 40)),
        "recruitability": int(behavior_score * 100)
    }

    final_score = (
        SEMANTIC_WEIGHT * semantic_score +
        SKILL_WEIGHT * skill_score +
        EXPERIENCE_WEIGHT * exp_score +
        BEHAVIOR_WEIGHT * behavior_score +
        CAREER_WEIGHT * career_score
    ) * 100
    
    return {
        "final_score": round(final_score, 1),
        "components": {
            "semantic": round(semantic_score * 100, 1),
            "skill": round(skill_score * 100, 1),
            "experience": round(exp_score * 100, 1),
            "behavior": round(behavior_score * 100, 1),
            "career": round(career_score * 100, 1)
        },
        "radar_metrics": radar_metrics
    }
