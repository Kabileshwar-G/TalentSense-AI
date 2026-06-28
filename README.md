# 🧬 TalentSense AI - India Runs × Redrob Hackathon

**TalentSense AI** is a next-generation AI Recruitment Decision Support Platform. It moves beyond traditional keyword-based resume screening by leveraging semantic search, contextual career evaluation, and actionable AI reasoning to help recruiters make data-driven hiring decisions.

---

## 🎯 Problem Statement
Recruiters rely heavily on boolean keyword matching. If a candidate uses "Pinecone" but the Job Description says "Qdrant", traditional ATS systems reject them. This leads to high false negatives and creates a massive bottleneck for talent acquisition teams.

## 🚀 Our Solution
TalentSense AI reasons about candidate fit exactly like a senior tech recruiter would. It understands that someone who built "semantic retrieval pipelines" is qualified for a "vector search" role, even if the exact keywords don't match.

### ✨ Key Features
- **Semantic Ranking:** Ranks candidates using Sentence Transformers, capturing the *meaning* of their experience, not just matching strings.
- **Recruiter Metrics (Radar):** Evaluates `Production ML`, `Startup Fit`, `Search Systems`, and `Enterprise Engineering` based on deep contextual hints.
- **Evidence-Based Explanations:** Defends every recommendation using concrete evidence extracted directly from the candidate's profile.
- **Recruitability Scoring:** Heuristically determines candidate reliability based on profile completeness and response indicators.
- **AI Hiring Simulator:** Allows recruiters to adjust JD parameters (e.g., lower experience requirement) on the fly and immediately see how it shifts the talent pool.

---

## 🏗️ Architecture

```mermaid
graph TD
    JD[Job Description] --> Parser[Document Parser]
    RES[Candidate Profiles] --> Parser
    Parser --> FE[Feature Engineering]
    FE --> EMB[Semantic Embeddings Model]
    EMB --> SCORE[Scoring Engine]
    SCORE --> REC[Recommendation Engine]
    REC --> EXP[Explainability Layer]
    EXP --> UI[Streamlit Dashboard]
```

## 🛠️ Tech Stack
- **Frontend/UI:** Streamlit
- **Backend Logic:** Python 3
- **NLP & Embeddings:** `sentence-transformers`, `spacy`
- **Data Manipulation:** `pandas`, `numpy`
- **Document Parsing:** `PyMuPDF` (fitz)

---

## 📂 Project Structure
```
TalentSense-AI/
├── app/
│   ├── ai/               # Local embeddings and model registry
│   ├── parser/           # Document parsing logic for PDFs, Word, JSON
│   ├── pipeline/         # Fast-filter engine for candidate iteration
│   ├── ranking/          # Scoring algorithms & recruiter metrics
│   ├── recommendation/   # Action recommendations (Strong/Potential)
│   └── explainability/   # Evidence extraction & AI reasoning
├── datasets/             # Sample data for testing
├── outputs/              # Where submission.xlsx is saved
├── main.py               # Streamlit application entry point
└── generate_submission.py # CLI script for generating final ranking
```

---

## ⚙️ Installation & Usage

1. **Clone the repository:**
   ```bash
   git clone https://github.com/Kabileshwar-G/TalentSense-AI.git
   cd TalentSense-AI
   ```

2. **Install requirements:**
   ```bash
   pip install -r requirements.txt
   ```

3. **Run the Interactive Dashboard:**
   ```bash
   python -m streamlit run main.py
   ```
   *Open `http://localhost:8501` in your browser.*

4. **Generate the Official Ranked Output (`submission.xlsx`):**
   ```bash
   python generate_submission.py
   ```
   *The ranked candidate file will be saved in `outputs/submission.xlsx`.*

---

## 🔮 Future Scope
- **LLM Integration:** Plug in Gemini/Claude to power even deeper, conversational AI Verdicts.
- **GitHub/Portfolio Scraping:** Automatically fetch and evaluate candidate open-source contributions.
- **Automated Interview Outreach:** Draft personalized outreach emails based on the candidate's specific "Strong Matches" profile.

---

## 👥 Team
Built with ❤️ for the **India Runs Data and AI Challenge**.
