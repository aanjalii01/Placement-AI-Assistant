"""
Job Description Matcher.

Demonstrates the core GenAI/RAG building blocks explicitly:
  1. Embeddings  - Gemini embedding model turns resume chunks + JD into vectors
  2. Vector DB   - FAISS (IndexFlatIP over L2-normalized vectors = cosine similarity)
  3. LLM         - Gemini reasons over the raw text to explain the *why* behind the score
                   (embeddings alone give a similarity number, not a skill list)
"""
import re

import faiss
import numpy as np

from app.services.llm_service import get_embeddings, ask_json, prompt_skill_gap


def _chunk_text(text: str, chunk_size: int = 500, overlap: int = 50) -> list[str]:
    """Simple fixed-size character chunker (good enough for resume-length text)."""
    text = re.sub(r"\s+", " ", text).strip()
    if not text:
        return []
    chunks = []
    start = 0
    while start < len(text):
        end = start + chunk_size
        chunks.append(text[start:end])
        start = end - overlap
    return chunks


def _normalize(vectors: np.ndarray) -> np.ndarray:
    norms = np.linalg.norm(vectors, axis=1, keepdims=True)
    norms[norms == 0] = 1e-8
    return vectors / norms


def compute_match_score(resume_text: str, job_description: str, top_k: int = 5) -> float:
    """
    Chunks the resume, embeds every chunk plus the JD, and builds a FAISS
    IndexFlatIP (inner product) over L2-normalized vectors so the inner
    product equals cosine similarity. Returns the average similarity of the
    top-k most relevant resume chunks, scaled to a 0-100 match score.
    """
    embeddings = get_embeddings()

    chunks = _chunk_text(resume_text)
    if not chunks:
        return 0.0

    resume_vectors = np.array(embeddings.embed_documents(chunks), dtype="float32")
    jd_vector = np.array([embeddings.embed_query(job_description)], dtype="float32")

    resume_vectors = _normalize(resume_vectors)
    jd_vector = _normalize(jd_vector)

    dim = resume_vectors.shape[1]
    index = faiss.IndexFlatIP(dim)
    index.add(resume_vectors)

    k = min(top_k, len(chunks))
    similarities, _ = index.search(jd_vector, k)

    avg_similarity = float(np.mean(similarities[0]))  # roughly in [-1, 1], usually [0, 1]
    score = max(0.0, min(100.0, avg_similarity * 100))
    return round(score, 2)


def analyze_gap(resume_text: str, job_description: str) -> dict:
    """LLM-based skill-gap analysis: matching skills, missing skills, suggestions."""
    try:
        result = ask_json(prompt_skill_gap(resume_text, job_description))
        return {
            "matching_skills": result.get("matching_skills", []),
            "missing_skills": result.get("missing_skills", []),
            "suggestions": result.get("suggestions", ""),
        }
    except Exception as exc:
        return {"matching_skills": [], "missing_skills": [], "suggestions": f"Analysis failed: {exc}"}
