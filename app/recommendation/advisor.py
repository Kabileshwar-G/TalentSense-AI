def generate_recommendation(scores):
    final_score = scores["final_score"]
    
    # Calculate confidence based on variance of sub-scores
    comps = scores["components"]
    low_scores = sum(1 for v in comps.values() if v < 40)
    
    if final_score >= 65:
        decision = "Strong Match"
        action = "Schedule Interview"
        confidence = "High (92%)" if low_scores == 0 else "Medium (75%)"
        risk = "Low"
    elif final_score >= 50:
        decision = "Potential Match"
        action = "Shortlist for Review"
        confidence = "Medium (80%)" if low_scores <= 1 else "Low (60%)"
        risk = "Medium"
    else:
        decision = "Not Recommended"
        action = "Reject"
        confidence = "High (95%)"
        risk = "High"
        
    # Calculate explicit hiring decision reasons
    reasons = []
    radar = scores.get("radar_metrics", {})
    
    if radar.get("production_ml", 0) > 70:
        reasons.append("Production AI experience detected")
    if radar.get("startup_fit", 0) > 70:
        reasons.append("Startup/Builder mindset aligned")
    if radar.get("enterprise_engineering", 0) > 70:
        reasons.append("High enterprise engineering / consulting bias")
    if comps["behavior"] > 70:
        reasons.append("Active on platform and strong engagement signals")
    if comps["career"] > 80:
        reasons.append("Career trajectory shows strong progression")
        
    if not reasons:
        reasons.append("Meets baseline requirements")

    return {
        "decision": decision,
        "action": action,
        "confidence": confidence,
        "risk_level": risk,
        "hiring_decision_reasons": reasons
    }
