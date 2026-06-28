def compute_skill_overlap(jd_skills, candidate_skills):
    if not jd_skills: return 0.0
    jd_set = set(jd_skills)
    cand_set = set(candidate_skills)
    overlap = len(jd_set.intersection(cand_set))
    
    # A candidate shouldn't be penalized for not having EVERY skill, 
    # especially since some are mutually exclusive (e.g. multiple Vector DBs).
    # We expect a good candidate to match around 30% of the raw keyword dump, capped at 7.
    required_matches = min(7, max(1, int(len(jd_set) * 0.3)))
    
    return min(1.0, overlap / required_matches)
