import os

def read_jd_file(filepath):
    ext = os.path.splitext(filepath)[1].lower()
    text = ""
    if ext == ".pdf":
        import fitz  # PyMuPDF
        with fitz.open(filepath) as doc:
            for page in doc:
                text += page.get_text()
    elif ext == ".docx":
        import docx
        doc = docx.Document(filepath)
        text = "\n".join([para.text for para in doc.paragraphs])
    else:
        # Default to txt/raw
        with open(filepath, 'r', encoding='utf-8', errors='ignore') as f:
            text = f.read()
    return text

def parse_jd(text):
    # In a real scenario, this would be LLM-extracted during pre-computation.
    # We use a comprehensive list of skills mentioned in the JD.
    return {
        "raw_text": text,
        "required_skills": [
            "python", "embeddings", "retrieval", "ranking", 
            "sentence-transformers", "bge", "e5",
            "pinecone", "weaviate", "qdrant", "milvus", "opensearch", "elasticsearch", "faiss",
            "ndcg", "mrr", "map", "a/b test", "llm", "fine-tuning", "lora", "qlora", "peft"
        ],
        "required_experience": 6 # JD says 5-9, target is 6-8
    }
