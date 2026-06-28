from app.parser.jd_parser import read_jd_file, parse_jd
from app.parser.resume_parser import parse_candidates
from app.ranking.scorer import score_candidate
from app.recommendation.advisor import generate_recommendation
from app.explainability.explainer import generate_explanation
from app.evaluation.submission import generate_submission

class RecruitmentEngine:
    def __init__(self):
        pass
        
    def run(self, jd_path, candidates_path):
        jd_text = read_jd_file(jd_path)
        jd_data = parse_jd(jd_text)
        candidates = parse_candidates(candidates_path)
        
        results = []
        for cand in candidates:
            scores = score_candidate(jd_data, cand)
            rec = generate_recommendation(scores)
            expl = generate_explanation(jd_data, cand, scores, rec)
            
            results.append({
                "candidate": cand,
                "scores": scores,
                "recommendation": rec,
                "explainability": expl
            })
            
        results.sort(key=lambda x: x["scores"]["final_score"], reverse=True)
        generate_submission(results, output_path="outputs/submission.csv")
        return results
