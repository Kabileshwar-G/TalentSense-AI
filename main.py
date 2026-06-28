import os
import sys
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

import streamlit as st
import pandas as pd
from app.pipeline.engine import RecruitmentEngine
from app.parser.jd_parser import read_jd_file, parse_jd
from app.ranking.scorer import score_candidate
from app.recommendation.advisor import generate_recommendation
from app.explainability.explainer import generate_explanation

# --- THEME & CONFIG ---
st.set_page_config(page_title="TalentSense AI", page_icon="🧬", layout="wide", initial_sidebar_state="collapsed")

st.markdown("""
<style>
    .hero-title { font-size: 3.5rem; font-weight: 800; color: #f8fafc; margin-bottom: 0px; padding-bottom: 0px; letter-spacing: -1px; }
    .hero-subtitle { font-size: 1.2rem; color: #94a3b8; margin-top: 5px; margin-bottom: 15px; font-weight: 500; }
    .hero-value-prop { font-size: 1rem; color: #cbd5e1; margin-bottom: 30px; font-style: italic; border-left: 3px solid #8b5cf6; padding-left: 15px; }
    .step-text { font-size: 1.1rem; color: #f8fafc; margin-bottom: 10px; font-weight: 600; }
    .step-number { background-color: #8b5cf6; color: white; padding: 2px 8px; border-radius: 50%; margin-right: 10px; font-size: 0.9rem; }
    .metric-card { background-color: #1e293b; border-radius: 12px; padding: 20px; margin: 10px 0px; border-top: 4px solid #8b5cf6; box-shadow: 0 4px 6px rgba(0,0,0,0.3); }
    .insight-card { background-color: #1e293b; border-radius: 12px; padding: 20px; margin: 10px 0px; border-top: 4px solid #10b981; box-shadow: 0 4px 6px rgba(0,0,0,0.3); }
    .exec-summary { background-color: #1e293b; border-radius: 12px; padding: 20px; margin: 20px 0px; border-left: 5px solid #8b5cf6; font-size: 1.1rem; line-height: 1.6; }
    .metric-value { font-size: 28px; font-weight: bold; color: #f8fafc; }
    .metric-label { font-size: 13px; color: #94a3b8; text-transform: uppercase; letter-spacing: 1px; }
    .stButton>button { background-color: #8b5cf6; color: white; border-radius: 8px; border: none; padding: 12px 24px; font-weight: bold; font-size: 1.1rem; transition: all 0.2s; width: 100%; margin-top: 25px; }
    .stButton>button:hover { background-color: #7c3aed; transform: translateY(-2px); box-shadow: 0 4px 12px rgba(139, 92, 246, 0.4); }
</style>
""", unsafe_allow_html=True)

if 'analyzed' not in st.session_state: st.session_state['analyzed'] = False
if 'results' not in st.session_state: st.session_state['results'] = []
if 'jd_data' not in st.session_state: st.session_state['jd_data'] = {}

if not st.session_state['analyzed']:
    st.markdown("<div class='hero-title'>🧬 TalentSense AI</div>", unsafe_allow_html=True)
    st.markdown("<div class='hero-subtitle'>Built for INDIA RUNS × Redrob</div>", unsafe_allow_html=True)
    st.markdown("<div class='hero-value-prop'>Uses semantic understanding, career progression, behavioral signals, and explainable AI—not just keyword matching.</div>", unsafe_allow_html=True)
    st.markdown("<div style='height: 20px;'></div>", unsafe_allow_html=True)
    
    col_steps, col_inputs = st.columns([1, 1.5])
    with col_steps:
        st.markdown("<div class='step-text'><span class='step-number'>1</span>Upload Job Description</div>", unsafe_allow_html=True)
        st.markdown("<div class='step-text'><span class='step-number'>2</span>Upload Candidate Profiles</div>", unsafe_allow_html=True)
        st.markdown("<div class='step-text'><span class='step-number'>3</span>AI Generates Ranked Shortlist</div>", unsafe_allow_html=True)
        
    with col_inputs:
        uploaded_jd = st.file_uploader("Upload Job Description (PDF, Word, TXT)", type=["txt", "pdf", "docx", "doc"])
        uploaded_candidates = st.file_uploader("Upload Candidate Profiles (CSV, JSON, Excel)", type=["csv", "json", "xlsx", "xls"])
        
        if st.button("🚀 Analyze Candidates"):
            if uploaded_jd is not None and uploaded_candidates is not None:
                with st.spinner("AI is reading the JD and parsing candidate profiles..."):
                    os.makedirs("datasets", exist_ok=True)
                    
                    # Preserve original extensions so parsers know what to do
                    jd_ext = os.path.splitext(uploaded_jd.name)[1]
                    cand_ext = os.path.splitext(uploaded_candidates.name)[1]
                    
                    temp_jd_path = f"datasets/temp_uploaded_jd{jd_ext}"
                    temp_cand_path = f"datasets/temp_uploaded_candidates{cand_ext}"
                    
                    with open(temp_jd_path, "wb") as f: f.write(uploaded_jd.getbuffer())
                    with open(temp_cand_path, "wb") as f: f.write(uploaded_candidates.getbuffer())
                    
                    engine = RecruitmentEngine()
                    try:
                        results = engine.run(temp_jd_path, temp_cand_path)
                        st.session_state['results'] = results
                        
                        jd_text = read_jd_file(temp_jd_path)
                        st.session_state['jd_data'] = parse_jd(jd_text)
                        
                        st.session_state['analyzed'] = True
                        st.rerun()
                    except ValueError as e:
                        st.error(f"Data Error: {str(e)}")
                    except Exception as e:
                        st.error(f"An unexpected error occurred during analysis: {str(e)}")
            else:
                st.error("Please upload both a Job Description and a Candidate Profiles file.")

if st.session_state['analyzed']:
    st.markdown("### 🧬 TalentSense AI Dashboard", unsafe_allow_html=True)
    
    results = st.session_state['results']
    jd_data = st.session_state['jd_data']
    
    avg_score = sum(r['scores']['final_score'] for r in results) / len(results) if results else 0
    strong_matches = sum(1 for r in results if r['recommendation']['decision'] == 'Strong Match')
    potential_matches = sum(1 for r in results if r['recommendation']['decision'] == 'Potential Match')
    
    all_missing = []
    for r in results: all_missing.extend(r['explainability']['missing_skills'])
    top_missing = max(set(all_missing), key=all_missing.count) if all_missing else "None"
    
    st.markdown(f"""
    <div class='exec-summary'>
    We analyzed <strong>{len(results)} candidates</strong>. We found <strong>{strong_matches} strong matches</strong> and <strong>{potential_matches} potential matches</strong>. 
    <br><br>
    The largest hiring bottleneck is <strong>{top_missing.capitalize()}</strong>. Candidates demonstrate strong baseline semantic experience but often lack explicit evidence in this specific evaluation or methodology area.
    </div>
    """, unsafe_allow_html=True)
        
    c1, c2, c3, c4 = st.columns(4)
    with c1: st.markdown(f"<div class='insight-card'><div class='metric-label'>Candidates</div><div class='metric-value'>{len(results)}</div></div>", unsafe_allow_html=True)
    with c2: st.markdown(f"<div class='insight-card'><div class='metric-label'>Strong Matches</div><div class='metric-value'>{strong_matches}</div></div>", unsafe_allow_html=True)
    with c3: st.markdown(f"<div class='insight-card'><div class='metric-label'>Avg Match Score</div><div class='metric-value'>{avg_score:.1f}</div></div>", unsafe_allow_html=True)
    with c4: st.markdown(f"<div class='insight-card'><div class='metric-label'>Skill Bottleneck</div><div class='metric-value'>{top_missing.capitalize()}</div></div>", unsafe_allow_html=True)
    
    tab1, tab2, tab3 = st.tabs(["📋 Ranked Candidates", "⚖️ Compare Candidates", "🎮 AI Hiring Simulator"])
    
    with tab1:
        st.markdown("### Recommended Shortlist")
        for i, res in enumerate(results[:10]):
            c = res['candidate']
            s = res['scores']
            rec = res['recommendation']
            expl = res['explainability']
            
            icon = "🏆" if i == 0 else "👤"
            with st.expander(f"{icon} {c['name']} | Score: {s['final_score']}/100 | {rec['decision']}"):
                if i == 0:
                    st.markdown("**🏆 Rank #1 Selection:** Best semantic alignment, strong production experience, and lowest hiring risk.", unsafe_allow_html=True)
                    st.markdown("<hr style='margin-top:0.5rem; margin-bottom:1rem;'>", unsafe_allow_html=True)
                
                col1, col2, col3 = st.columns([1.2, 1.3, 1.5])
                with col1:
                    st.markdown(f"<div class='metric-card'><div class='metric-label'>Recommended Action</div><div class='metric-value' style='font-size:20px;'>{rec['action']}</div></div>", unsafe_allow_html=True)
                    st.markdown(f"**Confidence:** {rec['confidence']}")
                    st.markdown("**Reason:**")
                    if rec.get('hiring_decision_reasons'):
                        st.caption(f"{rec['hiring_decision_reasons'][0]}")
                        
                    st.markdown(f"**Hiring Risk:** {rec['risk_level']}")
                    st.caption("Strongly aligned" if rec['risk_level'] == 'Low' else "Lacks deep production evidence" if rec['risk_level'] == 'Medium' else "Missing core baseline requirements")
                    
                    st.markdown(f"**Experience:** {c['years_experience']} years")
                with col2:
                    radar = s.get("radar_metrics", {})
                    st.markdown("**Recruiter Card (Metrics)**")
                    st.markdown(f"- Startup Fit: **{radar.get('startup_fit', 0)}**")
                    st.markdown(f"- Production ML: **{radar.get('production_ml', 0)}**")
                    st.markdown(f"- Search Systems: **{radar.get('search_systems', 0)}**")
                    st.markdown(f"- Enterprise Eng: **{radar.get('enterprise_engineering', 0)}**")
                    st.markdown("**Recruitability** <span title='Derived from profile completeness, recent activity, and response indicators'>ℹ️</span>", unsafe_allow_html=True)
                    stars = int((radar.get('recruitability', 50) / 100.0) * 5)
                    st.markdown(f"{'⭐' * stars}{'☆' * (5 - stars)}")
                    st.caption("- Profile completeness\n- Notice period\n- Activity")
                with col3:
                    st.markdown("**AI Reasoning**")
                    for line in expl['explanation_text'].split('\n'):
                        if line.strip(): st.write(line)
                            
    with tab2:
        st.markdown("### Head-to-Head Comparison")
        if not results:
            st.warning("No candidates to compare.")
        else:
            comp1, comp2 = st.columns(2)
            names = [r['candidate']['name'] for r in results]
            with comp1: cand1_name = st.selectbox("Candidate A", names, index=0)
            with comp2: cand2_name = st.selectbox("Candidate B", names, index=1 if len(names) > 1 else 0)
            
            if cand1_name and cand2_name:
                c1_data = next(r for r in results if r['candidate']['name'] == cand1_name)
                c2_data = next(r for r in results if r['candidate']['name'] == cand2_name)
                
                st.markdown("<hr>", unsafe_allow_html=True)
            
            metrics = [
                ("Overall Score", lambda c: c['scores']['final_score']),
                ("Experience (yrs)", lambda c: c['candidate']['years_experience']),
                ("Semantic Match", lambda c: c['scores']['components']['semantic']),
                ("Production ML", lambda c: c['scores'].get('radar_metrics', {}).get('production_ml', 0)),
                ("Startup Fit", lambda c: c['scores'].get('radar_metrics', {}).get('startup_fit', 0)),
                ("Search Systems", lambda c: c['scores'].get('radar_metrics', {}).get('search_systems', 0)),
                ("Enterprise Engineering", lambda c: c['scores'].get('radar_metrics', {}).get('enterprise_engineering', 0)),
                ("Recruitability", lambda c: c['scores'].get('radar_metrics', {}).get('recruitability', 50))
            ]
            
            for label, func in metrics:
                row = st.columns([1, 2, 2])
                row[0].write(f"**{label}**")
                
                v1 = func(c1_data)
                v2 = func(c2_data)
                
                s1, s2 = str(v1), str(v2)
                
                try:
                    val1, val2 = float(v1), float(v2)
                    if val1 > val2:
                        s1 = f"🟢 **{v1}**"
                        s2 = f"{v2}"
                    elif val2 > val1:
                        s2 = f"🟢 **{v2}**"
                        s1 = f"{v1}"
                    else:
                        s1 = f"**{v1}**"
                        s2 = f"**{v2}**"
                except:
                    s1 = f"**{v1}**"
                    s2 = f"**{v2}**"
                    
                row[1].write(s1)
                row[2].write(s2)
            
            st.markdown("<br>", unsafe_allow_html=True)
            
            winner_data = c1_data if c1_data['scores']['final_score'] > c2_data['scores']['final_score'] else c2_data
            loser_data = c2_data if c1_data['scores']['final_score'] > c2_data['scores']['final_score'] else c1_data
            
            w_name = winner_data['candidate']['name']
            l_name = loser_data['candidate']['name']
            
            st.markdown("### AI Verdict")
            
            verdict = f"**{w_name}** demonstrates stronger semantic alignment ({winner_data['scores']['components']['semantic']} vs {loser_data['scores']['components']['semantic']}) "
            if winner_data['scores'].get('radar_metrics', {}).get('production_ml', 0) > loser_data['scores'].get('radar_metrics', {}).get('production_ml', 0):
                verdict += "and deeper production backend experience. "
            else:
                verdict += "and better overall technical fit. "
                
            verdict += f"**{l_name}** meets some baseline criteria but lacks the same level of proven search/retrieval overlap."
            
            st.info(verdict)
            
            focus_points = []
            try:
                expl_text = winner_data['scores']['explainability']['explanation_text']
                if 'MRR/NDCG' in expl_text: focus_points.append("Ranking metrics (MRR/NDCG) and offline evaluation")
                if 'vector search' in expl_text: focus_points.append("Experience managing production vector search infrastructure")
                if 'search evaluation' in expl_text: focus_points.append("Examples of evaluating production search pipelines")
            except:
                pass
                
            if len(focus_points) < 2:
                focus_points.extend(["Scalability of semantic pipelines", "System architecture for high-throughput retrieval"])
                
            focus_text = "\n".join([f"✓ {f}" for f in set(focus_points)])
            st.markdown(f"**Suggested Interview Focus**\n{focus_text}")
            
            st.success(f"🏆 **Winner: {w_name}**")
        
    with tab3:
        st.markdown("### 🎮 AI Hiring Simulator (What-If Analysis)")
        sim_exp = st.slider("Required Experience", 0, 15, jd_data.get("required_experience", 5))
        sim_skills = st.multiselect("Required Skills", jd_data.get("required_skills", []), default=jd_data.get("required_skills", []))
        
        if st.button("Simulate New Rankings"):
            with st.spinner("Simulating..."):
                sim_jd = jd_data.copy()
                sim_jd["required_experience"] = sim_exp
                sim_jd["required_skills"] = sim_skills
                
                sim_results = []
                for r in st.session_state['results']:
                    cand = r['candidate']
                    scores = score_candidate(sim_jd, cand)
                    rec = generate_recommendation(scores)
                    expl = generate_explanation(sim_jd, cand, scores, rec)
                    sim_results.append({"candidate": cand, "scores": scores, "recommendation": rec, "explainability": expl})
                    
                sim_results.sort(key=lambda x: x["scores"]["final_score"], reverse=True)
                
                st.write("#### Simulated Top 3")
                for sr in sim_results[:3]:
                    st.write(f"**{sr['candidate']['name']}** - New Score: {sr['scores']['final_score']} ({sr['recommendation']['action']})")

    if st.button("Reset Analysis", key="reset_btn"):
        st.session_state['analyzed'] = False
        st.rerun()
