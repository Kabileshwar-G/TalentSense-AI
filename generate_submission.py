import os
import time
import json
import gzip
import csv
import pandas as pd

from app.parser.jd_parser import parse_jd, read_jd_file
from app.parser.resume_parser import parse_official_candidate
from app.pipeline.fast_filter import filter_top_k
from app.ranking.scorer import score_candidate
from app.recommendation.advisor import generate_recommendation
from app.explainability.explainer import generate_explanation

def generate_submission(jd_path, candidates_path, output_csv):
    start_time = time.time()
    
    print(f"Reading JD from {jd_path}...")
    jd_text = read_jd_file(jd_path)
    jd_data = parse_jd(jd_text)
    
    print(f"Streaming and fast-filtering candidates from {candidates_path}...")
    
    def candidate_stream(path):
        ext = os.path.splitext(path)[1].lower()
        if ext == ".gz":
            with gzip.open(path, "rt", encoding="utf-8") as f:
                for line in f:
                    if line.strip():
                        yield parse_official_candidate(json.loads(line))
        else:
            with open(path, "r", encoding="utf-8") as f:
                for line in f:
                    if line.strip():
                        yield parse_official_candidate(json.loads(line))
                        
    # Phase 1: Fast Heuristic Filter (100k -> 1000)
    top_1000 = filter_top_k(candidate_stream(candidates_path), k=1000)
    print(f"Phase 1 complete in {time.time() - start_time:.2f} seconds. Filtered to Top 1000.")
    
    # Phase 2: Semantic Scoring
    print("Running semantic scoring on Top 1000...")
    results = []
    for cand in top_1000:
        scores = score_candidate(jd_data, cand)
        rec = generate_recommendation(scores)
        expl = generate_explanation(jd_data, cand, scores, rec)
        
        results.append({
            "candidate_id": cand["candidate_id"],
            "score": scores["final_score"] / 100.0, # Normalizing back to 0-1 for the hackathon CSV
            "reasoning": expl["reasoning"]
        })
        
    # Phase 3: Sort and Output Top 100
    # Break ties deterministically by cand ID as required by the spec
    results.sort(key=lambda x: (-x["score"], x["candidate_id"]))
    top_100 = results[:100]
    
    # Break ties deterministically if needed by cand ID (although rare for float precision)
    # The submission spec requires non-increasing scores.
    
    # Prepare data for Excel
    submission_data = []
    for rank, r in enumerate(top_100, 1):
        submission_data.append({
            "candidate_id": r["candidate_id"],
            "rank": rank,
            "score": round(r["score"], 4),
            "reasoning": r["reasoning"]
        })
            
    # Create final submission dataframe
    submission_df = pd.DataFrame(submission_data)
    
    # Save to Excel
    output_path = os.path.join("outputs", "submission.xlsx")
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    submission_df.to_excel(output_path, index=False)
    
    print(f"\n✅ Processing complete!")
    print(f"📊 Saved {len(submission_df)} ranked candidates to: {output_path}")

if __name__ == "__main__":
    JD_PATH = r"d:\Projects\INDIA RUNS\[PUB] India_runs_data_and_ai_challenge\India_runs_data_and_ai_challenge\job_description.docx"
    CANDIDATES_PATH = r"d:\Projects\INDIA RUNS\[PUB] India_runs_data_and_ai_challenge\India_runs_data_and_ai_challenge\candidates.jsonl"
    OUTPUT_PATH = "outputs/submission.csv"
    
    if not os.path.exists(JD_PATH):
        print(f"JD file not found at {JD_PATH}. Please provide a valid path.")
    elif not os.path.exists(CANDIDATES_PATH):
        print(f"Candidates file not found at {CANDIDATES_PATH}. Please provide a valid path.")
    else:
        generate_submission(JD_PATH, CANDIDATES_PATH, OUTPUT_PATH)
