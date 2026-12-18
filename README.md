# Cogniva

Cogniva is a full-stack study platform that turns uploaded PDFs into summaries, interactive quizzes, flashcards, and document-grounded chat sessions. Built with a React (Vite) frontend, a FastAPI backend, and MongoDB for persistence.

## Features

- **Document Processing:** Upload PDFs, extract text on the backend via PyMuPDF, and store structured content with size limits enforced for MongoDB compatibility.
- **AI Study Tools:** Generate summaries, flashcards, and multiple-choice quizzes directly from uploaded documents, or chat with a specific document's content.
- **Study Workflows & Tracking:** Dedicated Study Mode, quiz results history, bookmarking, and an analytics dashboard to track progress across documents.
- **Authentication:** User registration, login, and protected routes backed by JWT authentication.

## Tech Stack

- **Frontend:** React, Vite, CSS, Axios/Fetch API client
- **Backend:** FastAPI, Python, PyMuPDF, Google Generative AI
- **Database:** MongoDB Atlas
- **Deployment:** Docker (backend), Vercel (frontend)

## Project Structure

```text
Cogniva/
├── backend/
│   ├── routes/          # API endpoints (auth, documents, ai, chat, flashcards, quiz, bookmarks, analytics)
│   ├── services/        # Business logic (PDF extraction, LLM integration, quiz/flashcard/chat generation)
│   ├── utils/           # Security and auth helpers
│   ├── config.py        # Environment configuration
│   ├── database.py      # MongoDB connection and indexes
│   ├── dependencies.py  # FastAPI dependencies
│   ├── main.py          # App entry point and router registration
│   ├── Dockerfile
│   └── requirements.txt
└── frontend/
    ├── src/
    │   ├── components/  # Reusable UI components and route guards
    │   ├── pages/       # Dashboard, Documents, StudyMode, Quiz, Flashcards, Chat, Analytics, Bookmarks
    │   ├── services/    # API client configuration
    │   └── App.jsx
    ├── .env.example
    ├── vercel.json
    └── vite.config.js
```

## Local Setup

### Prerequisites
- Python 3.10+
- Node.js 18+
- MongoDB Atlas cluster (or local MongoDB instance)

### 1. Backend
```bash
cd backend
python -m venv venv
# Windows: venv\Scripts\activate
# macOS/Linux: source venv/bin/activate
pip install -r requirements.txt
```

Create a `backend/.env` file with your configuration (see `backend/config.py` for exact variable names):
```env
MONGO_URI=your_mongodb_connection_string
SECRET_KEY=your_jwt_secret
GEMINI_API_KEY=your_api_key
```

Run the server:
```bash
uvicorn main:app --reload
```

### 2. Frontend
```bash
cd frontend
npm install
cp .env.example .env
```

Update `frontend/.env` with your backend URL, then start the dev server:
```bash
npm run dev
```

## Docker (Backend)

```bash
cd backend
docker build -t cogniva-backend .
docker run -p 8000:8000 --env-file .env cogniva-backend
```

## License

MIT
