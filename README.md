# Placement & Interview Prep AI Assistant 

A GenAI-powered assistant that helps students prepare for placements: ATS
resume analysis, job-description matching, resume improvement, cover letter
generation, mock HR/technical interviews with scoring, coding question
generation, a personalized learning roadmap, and a performance dashboard.

## Tech stack

| Layer      | Tech |
|------------|------|
| Frontend   | React + Tailwind CSS (Vite) |
| Backend    | FastAPI (Python) |
| LLM        | Gemini API via LangChain |
| Embeddings | Gemini embeddings (`models/embedding-001`) |
| Vector DB  | FAISS (`IndexFlatIP` over normalized vectors = cosine similarity) |
| Database   | PostgreSQL |
| Auth       | JWT (python-jose + passlib/bcrypt) |
| Deployment | Docker + docker-compose |

## Where each GenAI concept actually lives in the code

| Concept | Where |
|---|---|
| **LLM** (Gemini) | `backend/app/services/llm_service.py` — `get_llm()`, used by every feature |
| **Prompt Engineering** | Every `prompt_*` function in `llm_service.py` — one template per feature, kept in one file so they're easy to compare/tune |
| **Embeddings** | `llm_service.get_embeddings()`, called from `matcher_service.py` |
| **Vector Database (FAISS)** | `services/matcher_service.py` — resume text is chunked, embedded, and indexed with `faiss.IndexFlatIP`; the job description is embedded and searched against it for a cosine-similarity match score |
| **RAG pattern** | The JD Matcher is a light RAG variant: retrieval (FAISS similarity) feeds a number, then the LLM is asked *separately* to reason over the raw text for the skill-gap list — retrieval and generation are deliberately split because embeddings are good at "how similar" and LLMs are good at "what's missing and why" |

## Project structure

```
placement-ai-assistant/
├── backend/
│   ├── app/
│   │   ├── main.py                     # FastAPI entrypoint
│   │   ├── core/                       # config.py, security.py (JWT, hashing)
│   │   ├── db/                         # database.py, models.py (SQLAlchemy)
│   │   ├── schemas/                    # Pydantic request/response models
│   │   ├── services/
│   │   │   ├── llm_service.py          # Gemini wrapper + ALL prompt templates
│   │   │   ├── resume_service.py       # PDF/text extraction + ATS scoring
│   │   │   ├── matcher_service.py      # FAISS embeddings + JD matching
│   │   │   └── interview_service.py    # mock interview Q&A + scoring
│   │   └── api/routes/                 # auth, resume, matcher, cover_letter,
│   │                                     roadmap, coding, interview, dashboard
│   ├── requirements.txt
│   └── Dockerfile
├── frontend/
│   ├── src/
│   │   ├── pages/                      # one page per feature
│   │   ├── components/                 # Layout, Sidebar, ProtectedRoute, ScoreBadge
│   │   ├── context/AuthContext.jsx
│   │   └── api/client.js               # axios instance with JWT header
│   ├── package.json
│   └── Dockerfile
├── docker-compose.yml
└── .env.example
```

## Feature → code map

| Feature | Backend route | Frontend page |
|---|---|---|
| ATS Resume Analyzer | `POST /api/resume/upload` | `pages/ResumeAnalyzer.jsx` |
| AI Resume Improver | `POST /api/resume/improve` | `pages/ResumeImprover.jsx` |
| Job Description Matcher | `POST /api/match` | `pages/JDMatcher.jsx` |
| Cover Letter Generator | `POST /api/cover-letter/generate` | `pages/CoverLetter.jsx` |
| Personalized Learning Roadmap | `POST /api/roadmap/generate` | `pages/Roadmap.jsx` |
| Coding Question Generator | `POST /api/coding-questions/generate` | `pages/CodingQuestions.jsx` |
| AI Mock HR Interview | `POST /api/interview/start` + `/answer` (`interview_type="hr"`) | `pages/MockInterview.jsx` (`/interview/hr`) |
| AI Mock Technical Interview | same routes (`interview_type="technical"`) | `pages/MockInterview.jsx` (`/interview/technical`) |
| Interview Performance Dashboard | `GET /api/dashboard/summary` | `pages/PerformanceDashboard.jsx` |
| JWT Authentication | `core/security.py`, `api/routes/auth.py` | `context/AuthContext.jsx` |

Mock HR and Mock Technical interviews share **one** backend route set and
**one** React page (`MockInterview.jsx`), switched by an `interview_type`
param and a `:type` route param respectively — the question style, scoring
rubric, and summary all change via the `interview_type` argument threaded
into the prompt templates in `llm_service.py`. Add a third interview style
(e.g. "system design") by adding a `kind` branch in `prompt_interview_question`
and a new sidebar link.

## Getting a Gemini API key

1. Go to https://aistudio.google.com/app/apikey
2. Create a key and paste it into `GOOGLE_API_KEY` in your `.env` file.

## Running with Docker (recommended)

```bash
cp .env.example .env
# edit .env and set GOOGLE_API_KEY, JWT_SECRET_KEY

docker compose up --build
```

- Frontend: http://localhost:5173
- Backend docs (Swagger UI): http://localhost:8000/docs
- Postgres: localhost:5432

## Running locally without Docker

### 1. Database
Install PostgreSQL locally and create a database, or just run the `db`
service: `docker compose up db`.

### 2. Backend
```bash
cd backend
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt

cp ../.env.example .env         # then edit values — must be backend/.env, since
                                 # config.py loads ".env" relative to the working
                                 # directory uvicorn is started from
# make sure DATABASE_URL in .env points at localhost, not "db"

uvicorn app.main:app --reload --port 8000
```

### 3. Frontend
```bash
cd frontend
npm install
npm run dev
```
Visit http://localhost:5173. The Vite dev server proxies `/api` calls to
`http://localhost:8000` (see `vite.config.js`).

## First-time usage flow

1. Register an account at `/register` (optionally set a target role).
2. Go to **ATS Resume Analyzer**, upload a PDF/TXT resume, and review the score.
3. Go to **Job Description Matcher**, paste a real job posting, and see the
   match score plus missing skills.
4. Try a **Mock HR Interview** or **Mock Technical Interview** — answer 5
   questions and get an overall score + summary feedback.
5. Check **Performance Dashboard** to see interview history accumulate.

## Notes on the FAISS matching pipeline

`services/matcher_service.py`:
1. Splits the resume's extracted text into ~500-character overlapping chunks.
2. Embeds every chunk plus the full job description with Gemini embeddings.
3. L2-normalizes all vectors and builds a `faiss.IndexFlatIP` (inner product
   over normalized vectors = cosine similarity) from the resume chunks.
4. Searches the index with the JD vector, averages the top-k similarities,
   and scales to a 0–100 match score.
5. Separately asks Gemini to name matching/missing skills in plain text —
   deliberately not derived from the vector math, since "which skills are
   missing" is a reasoning task, not a similarity task.

## Extending this project

- **DOCX resume support**: `resume_service.extract_text` currently handles
  PDF and plain text; add `python-docx` for `.docx` uploads.
- **Persist FAISS indexes**: currently a fresh FAISS index is built per
  match request (fine for resume-sized text). For large document sets,
  save/load the index from `FAISS_CACHE_DIR` instead of rebuilding each time.
  the `.env.example` already reserves this directory.
- **Streaming interview chat**: the mock interview UI currently submits one
  answer at a time; swap to a streaming response for a more natural feel.
- **Multi-resume comparison**: `MatchResult` already stores `resume_id`, so
  a "best resume for this JD" view across multiple uploaded resumes is a
  small addition to `api/routes/matcher.py`.
