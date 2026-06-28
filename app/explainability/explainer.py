import json

def generate_explanation(jd_data, candidate, scores, recommendation):
    req_skills = set(jd_data.get("required_skills", []))
    cand_skills = set(candidate.get("skills", []))
    
    missing_skills = list(req_skills - cand_skills)
    matched_skills = list(req_skills.intersection(cand_skills))
    
    # Generate Semantic Reasoning (AI Reasoning)
    reasoning_lines = []
    
    # Inference rules for Vector DBs
    vdb_missing = [m for m in missing_skills if m in ['qdrant', 'milvus', 'pinecone', 'weaviate']]
    vdb_matched = [m for m in matched_skills if m in ['qdrant', 'milvus', 'pinecone', 'weaviate']]
    if vdb_missing and vdb_matched:
        reasoning_lines.append(f"Candidate used {vdb_matched[0].capitalize()}. Transitioning to {vdb_missing[0].capitalize()} is expected to be straightforward.")
        missing_skills = [m for m in missing_skills if m not in vdb_missing] # Remove from missing list
        
    # Inference rules for Evaluation metrics
    if 'mrr' in missing_skills or 'ndcg' in missing_skills:
        if 'retrieval' in matched_skills or 'ranking' in matched_skills or 'search' in matched_skills:
            reasoning_lines.append("Although evaluation metrics like MRR/NDCG aren't explicitly mentioned, the candidate has built production retrieval systems which usually require these concepts.")
            missing_skills = [m for m in missing_skills if m not in ['mrr', 'ndcg']]
            
    # Fallback reasoning
    if not reasoning_lines:
        if scores["components"]["semantic"] > 75:
            reasoning_lines.append("The candidate's career history demonstrates high contextual relevance to the role requirements.")
        elif matched_skills:
            reasoning_lines.append(f"Candidate has solid experience in {', '.join(matched_skills[:2])}.")
            
    if missing_skills:
        reasoning_lines.append(f"They lack explicit experience with {', '.join(missing_skills[:3])}, which slightly lowers confidence.")
        
    reasoning = "\n\n".join(reasoning_lines)
    
    # Evidence-based Strengths
    strengths = []
    if 'python' in cand_skills or 'java' in cand_skills or 'golang' in cand_skills:
        strengths.append("Strong core backend/ecosystem programming knowledge")
    if 'retrieval' in cand_skills or 'ranking' in cand_skills or 'search' in cand_skills:
        strengths.append("Worked on semantic retrieval or ranking pipelines")
    if 'api' in cand_skills or 'backend' in cand_skills or 'deploy' in cand_skills:
        strengths.append("Experience deploying scalable APIs")
    if 'recommendation' in cand_skills:
        strengths.append("Built recommendation systems")
    if scores["components"]["experience"] >= 100:
        strengths.append(f"Production backend engineering experience ({candidate.get('years_experience', 0)}+ years)")
        
    if not strengths and matched_skills:
         strengths.append(f"Demonstrated experience with {', '.join(matched_skills[:3])}")
             
    # Evidence-based Gaps (Defensible phrasing)
    gaps = []
    if 'mrr' in missing_skills or 'ndcg' in missing_skills:
        gaps.append("No explicit evidence of offline ranking evaluation (MRR/NDCG) was identified in the available profile information.")
    if 'qdrant' in missing_skills and 'milvus' in missing_skills and 'pinecone' in missing_skills:
        gaps.append("No explicit evidence of vector search infrastructure was identified in the available profile information.")
    if 'ranking' in missing_skills or 'retrieval' in missing_skills:
        gaps.append("Limited explicit production search evaluation examples.")
    
    if not gaps and missing_skills:
        gaps.append(f"Lacks explicit mentions of specific tooling ({', '.join(missing_skills[:2])}) in the available profile information.")
        
    explanation = "Recommended because:\n\n"
    for s in strengths:
        explanation += f"✔ {s}\n"
        
    if gaps:
        explanation += "\nPotential Gaps:\n\n"
        for g in gaps:
            explanation += f"• {g}\n"
            
    if reasoning_lines:
        explanation += "\nAI Transition Inference:\n\n" + reasoning
            
    return {
        "explanation_text": explanation,
        "reasoning": reasoning,
        "missing_skills": missing_skills,
        "related_skills": [],
        "strengths": strengths
    }
