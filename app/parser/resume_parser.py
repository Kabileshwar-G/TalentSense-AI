import pandas as pd
import os
import json
import gzip

def parse_official_candidate(candidate_dict):
    """Parses a single candidate dict from the official schema into our internal structure."""
    prof = candidate_dict.get("profile", {})
    name = str(prof.get("anonymized_name") or "Unknown Candidate")
    years_exp = prof.get("years_of_experience", 0)
    
    # Extract skills
    skills = []
    for s in candidate_dict.get("skills", []):
        skills.append(str(s.get("name") or "").lower())
        
    # Build raw_text for semantic match
    raw_parts = []
    raw_parts.append(str(prof.get("headline") or ""))
    raw_parts.append(str(prof.get("summary") or ""))
    
    career_prog = []
    for job in candidate_dict.get("career_history", []):
        desc = str(job.get("description") or "")
        title = str(job.get("title") or "")
        company = str(job.get("company") or "")
        career_prog.append(f"{title} at {company}. {desc}")
        raw_parts.append(f"{title} at {company}. {desc}")
        
    for edu in candidate_dict.get("education", []):
        raw_parts.append(f"{str(edu.get('degree') or '')} in {str(edu.get('field_of_study') or '')} from {str(edu.get('institution') or '')}")
        
    raw_text = " ".join(skills) + " " + " ".join(raw_parts)
    
    # Extract behavioral signals
    signals = candidate_dict.get("redrob_signals", {})
    
    return {
        "candidate_id": str(candidate_dict.get("candidate_id", "Unknown")),
        "name": name,
        "years_experience": years_exp,
        "skills": skills,
        "career_progression": " | ".join(career_prog),
        "raw_text": raw_text,
        "original_data": candidate_dict,
        "signals": signals
    }

def parse_candidates(filepath):
    ext = os.path.splitext(filepath)[1].lower()
    
    if ext == ".gz":
        # Handle .jsonl.gz
        with gzip.open(filepath, "rt", encoding="utf-8") as f:
            candidates = [parse_official_candidate(json.loads(line)) for line in f if line.strip()]
        return candidates
    elif ext == ".jsonl":
        with open(filepath, "r", encoding="utf-8") as f:
            candidates = [parse_official_candidate(json.loads(line)) for line in f if line.strip()]
        return candidates
    elif ext == ".json":
        with open(filepath, "r", encoding="utf-8") as f:
            data = json.load(f)
            # If it's a list, parse each
            if isinstance(data, list):
                if len(data) > 0 and "profile" in data[0]:
                    return [parse_official_candidate(c) for c in data]
            
        # Fallback to pandas for old simple json
        df = pd.read_json(filepath)
    elif ext in [".xls", ".xlsx"]:
        df = pd.read_excel(filepath)
    else:
        df = pd.read_csv(filepath)
        
    required_cols = ["name", "skills"]
    missing_cols = [col for col in required_cols if col not in df.columns]
    if missing_cols:
        raise ValueError(f"The uploaded candidate file is missing required columns: {', '.join(missing_cols)}")
        
    candidates = []
    for _, row in df.iterrows():
        skills_raw = str(row.get("skills", ""))
        candidates.append({
            "candidate_id": str(row.get("candidate_id", "Unknown")),
            "name": str(row.get("name", "Unknown Candidate")),
            "years_experience": float(row.get("years_experience", 0)),
            "skills": [s.strip().lower() for s in skills_raw.split(",") if s.strip()],
            "projects": str(row.get("projects", "")),
            "career_progression": str(row.get("career_progression", "")),
            "raw_text": f"{skills_raw} {row.get('projects', '')} {row.get('career_progression', '')}",
            "signals": {"behavioral_score_fallback": float(row.get("behavioral_score", 0.5))}
        })
    return candidates
