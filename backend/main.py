from fastapi import FastAPI, UploadFile, File, Form
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse, HTMLResponse
from fastapi import BackgroundTasks
import os
import shutil
from typing import List
import fitz  # PyMuPDF
import docx
from sentence_transformers import SentenceTransformer
import numpy as np
import faiss
import google.generativeai as genai
import pytesseract
from PIL import Image

app = FastAPI()

# Allow CORS for frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

UPLOAD_DIR = "uploaded_docs"
os.makedirs(UPLOAD_DIR, exist_ok=True)

# In-memory session storage
sessions = {}

# Load embedding model
embedder = SentenceTransformer("all-MiniLM-L6-v2")

# Configure Gemini API key
GENAI_API_KEY = os.getenv("GOOGLE_API_KEY")
if not GENAI_API_KEY:
    print("Warning: GOOGLE_API_KEY environment variable not set!")
    GENAI_API_KEY = "AIzaSyAet4TBvMsL6OOZPU8Xtt7HXhlnFGKYOpI"  # Replace with your actual API key
genai.configure(api_key=GENAI_API_KEY)

# Print available models
print("Available Gemini models and supported methods:")
try:
    for m in genai.list_models():
        print(f"{m.name}: {m.supported_generation_methods}")
except Exception as e:
    print(f"Error listing Gemini models: {e}")

# Use the correct model name for Gemini
GEMINI_MODEL = "models/gemini-2.0-flash"

def ask_gemini(prompt):
    try:
        model = genai.GenerativeModel(GEMINI_MODEL)
        response = model.generate_content(prompt)
        return response.text
    except Exception as e:
        print(f"Error calling Gemini: {e}")
        try:
            available = [f"{m.name}: {m.supported_generation_methods}" for m in genai.list_models()]
            return f"Error: {e}\nAvailable models: {available}"
        except Exception as e2:
            return f"Error: {e}\nAlso failed to list models: {e2}"

def extract_text_pdf(path):
    doc = fitz.open(path)
    text = ""
    for page in doc:
        page_text = page.get_text()
        if not page_text.strip():
            pix = page.get_pixmap(dpi=300)
            img = Image.frombytes("RGB", [pix.width, pix.height], pix.samples)
            ocr_text = pytesseract.image_to_string(img)
            text += ocr_text + "\n"
        else:
            text += page_text + "\n"
    return text

def extract_text_docx(path):
    doc = docx.Document(path)
    return "\n".join([p.text for p in doc.paragraphs])

def chunk_text(text, chunk_size=500, overlap=50):
    import re
    sentences = re.split(r'(?<=[.!?]) +', text)
    chunks = []
    cur = []
    cur_len = 0
    for sent in sentences:
        tokens = sent.split()
        if cur_len + len(tokens) > chunk_size:
            chunks.append(" ".join(cur))
            cur = cur[-overlap:] if overlap > 0 else []
            cur_len = len(cur)
        cur.extend(tokens)
        cur_len += len(tokens)
    if cur:
        chunks.append(" ".join(cur))
    return chunks

@app.post("/upload")
async def upload_files(files: List[UploadFile] = File(...), session_id: str = Form(...)):
    if session_id not in sessions:
        sessions[session_id] = {"chunks": [], "embeddings": None, "faiss_index": None, "docs": []}
    all_chunks = []
    for file in files:
        file_path = os.path.join(UPLOAD_DIR, file.filename)
        with open(file_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)
        if file.filename.lower().endswith(".pdf"):
            text = extract_text_pdf(file_path)
        elif file.filename.lower().endswith(".docx"):
            text = extract_text_docx(file_path)
        else:
            continue
        chunks = chunk_text(text)
        all_chunks.extend(chunks)
        sessions[session_id]["docs"].append(file.filename)
    if all_chunks:
        embeddings = embedder.encode(all_chunks, convert_to_numpy=True)
        if sessions[session_id]["faiss_index"] is None:
            index = faiss.IndexFlatL2(embeddings.shape[1])
            index.add(embeddings)
            sessions[session_id]["faiss_index"] = index
            sessions[session_id]["chunks"] = all_chunks
            sessions[session_id]["embeddings"] = embeddings
        else:
            sessions[session_id]["faiss_index"].add(embeddings)
            sessions[session_id]["chunks"].extend(all_chunks)
            sessions[session_id]["embeddings"] = np.vstack([sessions[session_id]["embeddings"], embeddings])
    return {"filenames": sessions[session_id]["docs"]}

@app.post("/chat")
async def chat(query: str = Form(...), session_id: str = Form(...)):
    if session_id not in sessions or not sessions[session_id]["chunks"]:
        return {"answer": "No documents uploaded for this session."}
    q_emb = embedder.encode([query], convert_to_numpy=True)
    D, I = sessions[session_id]["faiss_index"].search(q_emb, 3)
    context = "\n".join([sessions[session_id]["chunks"][i] for i in I[0]])
    prompt = (
        "You are an AI assistant. Use the following context to answer the question clearly and concisely. "
        "Format your answer in markdown with well-structured paragraphs, and use bullet points or numbered lists if helpful. "
        "Do not repeat the context. Be direct and helpful.\n\n"
        f"Context:\n{context}\n\n"
        f"Question: {query}\n"
        "Answer:"
    )
    try:
        answer = ask_gemini(prompt)
    except Exception as e:
        answer = f"Error: {e}"
    return {"answer": answer}

@app.post("/summarize")
async def summarize(session_id: str = Form(...)):
    if session_id not in sessions or not sessions[session_id]["chunks"]:
        return {"summary": "No documents uploaded for this session."}
    context = "\n".join(sessions[session_id]["chunks"][:10])
    prompt = (
        "Summarize the following document(s) in clear, well-structured markdown paragraphs for a general audience. "
        "Use bullet points if helpful. Be concise and avoid unnecessary repetition.\n\n"
        f"{context}\n\n"
        "Summary:"
    )
    try:
        summary = ask_gemini(prompt)
    except Exception as e:
        summary = f"Error: {e}"
    return {"summary": summary}

@app.get("/", response_class=HTMLResponse)
def root():
    return """
    <html>
        <head>
            <title>FastAPI Backend</title>
        </head>
        <body>
            <h1>✅ FastAPI Backend is Running</h1>
            <p>Available endpoints:</p>
            <ul>
                <li><code>POST /upload</code> - Upload PDF or DOCX files</li>
                <li><code>POST /chat</code> - Ask questions based on uploaded content</li>
                <li><code>POST /summarize</code> - Get summaries of uploaded content</li>
            </ul>
        </body>
    </html>
    """

@app.get("/favicon.ico")
def favicon():
    return JSONResponse(content=None, status_code=204)

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="127.0.0.1", port=8000, reload=True)
