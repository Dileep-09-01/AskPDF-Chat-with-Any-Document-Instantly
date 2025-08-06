# AI Document Chatbot (RAG)

A full-stack AI chatbot that allows users to upload PDF/DOCX documents and ask questions about them using Retrieval-Augmented Generation (RAG).

## Features
- Upload multiple PDF/DOCX files
- Chat interface to ask questions about uploaded docs
- Summarization of uploaded docs
- RAG pipeline: SentenceTransformers + FAISS/Chroma + OpenAI GPT-4

## Tech Stack
- **Frontend:** React.js
- **Backend:** FastAPI (Python)
- **Embeddings:** SentenceTransformers
- **Vector Store:** FAISS or Chroma
- **LLM:** OpenAI (or IBM Watsonx)

## Setup

### Backend
```bash
cd backend
python -m venv venv
venv\Scripts\activate  # On Windows
pip install -r requirements.txt
uvicorn main:app --reload
```

### Frontend
```bash
cd frontend
npm install
npm start
```

## Usage
1. Start backend and frontend servers.
2. Open [http://localhost:3000](http://localhost:3000) in your browser.
3. Upload PDF/DOCX files, ask questions, and get answers!

---
**Note:**
- Add your OpenAI API key in the backend as needed (see code comments).
- For production, set up environment variables and secure CORS.
