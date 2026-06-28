import pandas as pd
import os

def generate_submission(ranked_results, output_path="outputs/submission.csv"):
    data = []
    for rank, res in enumerate(ranked_results, start=1):
        data.append({
            "candidate_id": res["candidate"]["candidate_id"],
            "rank": rank,
            "score": res["scores"]["final_score"]
        })
    df = pd.DataFrame(data)
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    df.to_csv(output_path, index=False)
    return output_path
