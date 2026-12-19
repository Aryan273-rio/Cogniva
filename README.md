# Cogniva

**An AI study workspace that turns lecture PDFs into summaries, quizzes, flashcards and a document-grounded tutor, and points you at the topics you keep getting wrong.**

Upload a PDF, and Cogniva builds the study material for you. Every answer is generated from that document. Quiz results feed an analytics dashboard that shows your weak topics, and you can practise any of them with a focused quiz. The AI layer falls back to other providers when one is overloaded.

**Live demo:** https://cogniva-ruby.vercel.app  
**API docs:** https://cogniva-ox67.onrender.com/docs

---

## Features

- **PDF ingestion:** validates the file by its signature, enforces size and page limits, and extracts text with PyMuPDF.
- **AI summaries:** long documents are split into chunks, summarised in parallel, then combined into one structured summary (map-reduce). Summaries render Markdown and LaTeX.
- **Quiz generation:** creates multiple-choice questions, each tagged with a topic. Model output is validated, answers are normalised, and attempts are scored on the server.
- **Weak-topic detection:** tracks accuracy per topic across every attempt. Topics under 70% are flagged on the Analytics page.
- **Focused practice:** builds a new quiz from the passages that match a weak topic, so you practise exactly what you missed.
- **Quiz history:** every attempt is saved. Students can review each question, their answer, and the correct answer, grouped by attempt.
- **Saved AI tutor chats:** conversations are stored per document, with a sidebar to reopen, rename by first question, or delete them. Follow-up questions use earlier messages as context.
- **Document-grounded AI tutor:** answers from the most relevant passages in the document, and refuses to answer from outside it. Maths is rendered as LaTeX.
- **Saved flashcards:** generated per document. Students save the cards they want to revisit, and those are listed separately.
- **Analytics:** average, best and worst scores, recent attempts, per-topic accuracy, and weak topics per document.
- **Account security:** JWT authentication, bcrypt password hashing, and per-user data isolation on every route.

## Architecture

```
React + Vite (SPA)  ──HTTPS / JWT──▶  FastAPI  ──▶  MongoDB Atlas
                                         │          (users, documents, quizzes, attempts,
                                         │           flashcards, chat sessions)
                                         └──▶  AI providers, tried in order:
                                               Gemini → Groq → OpenRouter
```

- **Backend:** FastAPI with async Motor (MongoDB), Pydantic for validation, and routers organised by feature. Route handlers handle HTTP only. AI and PDF logic lives in `services/`.
- **AI layer (`services/llm_service.py`):** the only module that talks to model providers. It tries each provider and model in a configured order, retries only transient errors (overload, rate limit, timeout) with backoff, and skips past errors that retrying won't fix, such as a retired model name or a bad key.
- **Frontend:** React Router with protected routes, a central Axios client that attaches the token and handles expiry, a custom CSS design system, and a shared Markdown and LaTeX renderer (`RichText`).

## Engineering decisions

| Problem | Approach |
|---|---|
| Long lecture notes exceed the model's context window | Chunk on paragraph boundaries. Summaries use map-reduce. Quizzes and flashcards sample evenly across the whole document, so content from the end is not ignored. The tutor and focused practice retrieve the most relevant chunks by keyword overlap. |
| Model output is unreliable JSON | Strip accidental code fences, validate the structure, convert letter answers (`"A"`) to option text, drop malformed items, and require a minimum number of valid questions. |
| A single AI provider goes down or runs out of quota | Ordered provider fallback, with each provider's models tried in turn. A 503 is returned only when every option has failed. |
| Blocking AI and PDF calls stall the server | Those calls run in a thread pool, so other requests keep responding. |
| Race conditions creating duplicate users or saved cards | Unique indexes in MongoDB enforce the rule at the database level, and saved cards are added with conditional updates. |
| Users spoofing file types | Uploads are checked for the `%PDF-` signature, not the browser-supplied content type. Size is capped while reading, so oversized files are rejected before they're fully loaded. |
| Data leaks between users | Every query filters by the authenticated user's ID. Password hashes are excluded from request context. |
| Orphaned data after deletes | Deleting a document also removes its quizzes, attempts, flashcards and chat sessions. |
| Knowing what a student needs to practise | Each question is tagged with a topic when it's generated, and the tag is stored with every answer. Accuracy per topic is calculated from the full attempt history, so weak areas are based on evidence rather than guesswork. |
| Tutor answers that lose context | The last few messages of each saved chat are passed to the model, so follow-up questions are understood, while answers still come only from the document. |

## Tech stack

**Backend:** Python 3.13, FastAPI, Motor (async MongoDB), Pydantic v2, python-jose (JWT), passlib (bcrypt), PyMuPDF, Google Gen AI SDK, OpenAI-compatible client (Groq, OpenRouter), Docker

**Frontend:** React 19, Vite, React Router, Axios, react-markdown, remark-math and rehype-katex (LaTeX rendering with KaTeX)

**Data and infrastructure:** MongoDB Atlas, Render (API), Vercel (frontend)

## Running locally

**Prerequisites:** Python 3.13, Node.js 20+, a MongoDB Atlas connection string, and at least one AI provider key (Gemini, Groq or OpenRouter, all with free tiers).

```bash
# Backend
cd backend
python -m venv venv && source venv/bin/activate    # Windows: venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env        # add MONGO_URL, SECRET_KEY (32+ chars), and at least one AI key
uvicorn main:app --reload   # http://127.0.0.1:8000/docs

# Frontend
cd frontend
npm install
cp .env.example .env.local  # VITE_API_URL=http://127.0.0.1:8000
npm run dev                 # http://localhost:5173
```

Generate a secret key with:

```bash
python -c "import secrets; print(secrets.token_urlsafe(48))"
```

### Configuration

| Variable | Purpose |
|---|---|
| `MONGO_URL`, `DATABASE_NAME` | MongoDB connection |
| `SECRET_KEY`, `ACCESS_TOKEN_EXPIRE_MINUTES` | Token signing and lifetime |
| `LLM_PROVIDER_ORDER` | Provider order, e.g. `gemini,groq,openrouter` |
| `GEMINI_API_KEY`, `GEMINI_MODELS` | Google Gemini |
| `GROQ_API_KEY`, `GROQ_MODELS` | Groq |
| `OPENROUTER_API_KEY`, `OPENROUTER_MODELS` | OpenRouter |
| `MAX_UPLOAD_MB`, `MAX_PAGES` | Upload limits |
| `CORS_ORIGINS` | Allowed frontend origins |

## API overview

| Area | Endpoints |
|---|---|
| Auth | `POST /auth/register`, `POST /auth/login` |
| Documents | `POST /documents/upload`, `GET /documents/`, `GET /documents/{id}`, `DELETE /documents/{id}` |
| Summaries | `POST /ai/summary/{id}` |
| Quizzes | `POST /quiz/generate/{id}`, `POST /quiz/practice/{id}` (focused on weak topics), `GET /quiz/{id}`, `POST /quiz/submit/{id}`, `GET /quiz/history/{document_id}` |
| Flashcards | `POST /flashcards/generate/{id}`, `GET /flashcards/{id}`, `DELETE /flashcards/{id}`, `GET /flashcards/{id}/saved`, `POST`/`DELETE /flashcards/{id}/saved/{index}` |
| AI tutor | `GET`/`POST /chat/{document_id}/sessions`, `GET /chat/session/{id}`, `POST /chat/session/{id}/messages`, `DELETE /chat/session/{id}` |
| Analytics | `GET /analytics/` (scores, per-topic accuracy, weak topics) |
| Ops | `GET /health` |

Interactive documentation is generated automatically at `/docs`.

## Deployment

The app is deployed on free tiers:

| Part | Service | Notes |
|---|---|---|
| Frontend | Vercel | Root directory `frontend`. `vercel.json` rewrites routes to `index.html`, so deep links work. |
| API | Render (Docker) | Built from `backend/Dockerfile`. Health check at `/health`. |
| Database | MongoDB Atlas (M0) | Free shared cluster. |

The free API instance sleeps after about 15 minutes without traffic, so the first request after a pause can take up to a minute. Subsequent requests are fast.

## Current limitations

- Scanned PDFs (images without a text layer) are not supported yet. OCR would be the next addition.
- Chat and practice retrieval use keyword overlap rather than embeddings, so they can miss paraphrased questions.
- Topic names come from the model, so the same concept can occasionally appear under two slightly different names.
- Quiz questions on the take-quiz screen are shown as plain text. Maths renders in the review and flashcards.
- Quiz attempts made before topic tagging are grouped under "General".
- The backend has no automated test suite yet. Testing the AI fallback logic against a mocked provider is the next step.
- Login has no rate limiting, and AI calls have no per-user quota. These are the priority items before any public launch.

## Roadmap

- [ ] Rate limiting on auth and per-user AI quotas
- [ ] Pytest suite with mocked AI providers and MongoDB
- [ ] Topic-name normalisation, so related topics group together
- [ ] LaTeX rendering on the take-quiz screen
- [ ] OCR for scanned documents
- [ ] Embedding-based retrieval for the tutor and practice quizzes
- [ ] Spaced-repetition scheduling for saved flashcards

## What I learned

Building Cogniva taught me to design around unreliable external services: retries that only apply to transient failures, graceful degradation across providers, and validation of AI output before it reaches users. It also taught me to keep data isolated per user, to enforce integrity at the database layer, and to turn raw activity data, such as quiz answers, into something a student can act on.

## Author

**Aryan S V**. [GitHub](https://github.com/Aryan273-rio) · B.E. Computer Science, B.M.S. College of Engineering, Bengaluru
