# Cogniva

An AI study platform. Upload a PDF of your notes, then get an AI summary, a generated quiz, flashcards, and a chat that answers questions from your notes.

## How the site works

```
Browser (React, Vite)  ──HTTP + JWT──▶  FastAPI backend  ──▶  MongoDB (users, documents, quizzes...)
                                              │
                                              └──▶  Google Gemini API (summaries, quizzes, chat, flashcards)
```

1. **Register / log in.** The backend stores a bcrypt-hashed password and returns a JWT token. The browser keeps it in `localStorage`.
2. **Upload a PDF.** The backend checks the file is a real PDF, extracts the text with PyMuPDF, and saves it to MongoDB.
3. **Generate AI content.** Each feature sends the document text to Gemini. Long documents are split into chunks first. Results are saved, so the second visit is instant.
4. **Take a quiz.** Answers are scored on the server and saved as an attempt, which feeds the Analytics page.

## Folder map

```
Cogniva/
├── README.md
├── .gitignore
├── backend/
│   ├── main.py              App startup, CORS, routers, /health
│   ├── config.py            Reads settings from backend/.env
│   ├── database.py          MongoDB connection and indexes
│   ├── dependencies.py      Checks the JWT on protected routes
│   ├── requirements.txt     Python packages
│   ├── Dockerfile           For deploying the backend
│   ├── .env.example         Copy to .env and fill in
│   ├── routes/              HTTP endpoints (one file per feature)
│   ├── services/            AI and PDF logic (no HTTP here)
│   │   ├── llm_service.py   The ONLY place that calls Gemini (retries, fallback)
│   │   ├── text_utils.py    Chunking and passage search for long documents
│   │   ├── ai_service.py    Summaries
│   │   ├── quiz_service.py  Quiz generation and validation
│   │   ├── chat_service.py  Document Q&A
│   │   ├── flashcard_service.py
│   │   └── pdf_service.py   PDF text extraction
│   └── utils/security.py    Password hashing and token creation
└── frontend/
    ├── .env.example         Copy to .env.local for local development
    ├── package.json
    └── src/
        ├── App.jsx          Page routes
        ├── services/api.js  The one place that talks to the backend
        ├── components/      Shared UI (navbar, route guard, question card)
        └── pages/           One file per screen
```

**Rule of thumb:** routes handle HTTP, services handle AI and PDF work, and `llm_service.py` is the only file that talks to Gemini. To change the AI model, edit `GEMINI_MODELS` in `.env`.

## Run locally

**1. MongoDB.** Create a free cluster at MongoDB Atlas and copy its connection string.

**2. Backend**

```bash
cd backend
python -m venv venv
source venv/bin/activate          # Windows: venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env              # then fill in MONGO_URL, SECRET_KEY, GEMINI_API_KEY
uvicorn main:app --reload
```

Check it works: open http://127.0.0.1:8000/health (should show `{"status":"ok"}`). API docs are at http://127.0.0.1:8000/docs.

**3. Frontend**

```bash
cd frontend
npm install
cp .env.example .env.local
npm run dev
```

Open http://localhost:5173.

## Deploy

- **Backend:** Render, Railway, or Google Cloud Run, using `backend/Dockerfile`. Set every variable from `.env.example` in the host's dashboard. Use `/health` as the health check path.
- **Frontend:** Vercel or Netlify. Set `VITE_API_URL` to your backend's public URL.
- **Backend CORS:** set `CORS_ORIGINS` to your frontend's URL, for example `https://cogniva.vercel.app`.
- **Database:** MongoDB Atlas. Allow the backend host's IP address in the network settings.

## Notes

- Free Gemini quotas are too low for a public site. Use a paid plan and set a spending cap.
- Scanned PDFs (images without selectable text) are not supported yet.
