from fastapi import FastAPI, UploadFile, File, Form
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse, HTMLResponse, FileResponse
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
import io
import base64
import re
from pathlib import Path
import matplotlib.pyplot as plt
import matplotlib.patches as patches
import networkx as nx
from diagrams import Diagram, Cluster
from diagrams.aws.compute import EC2
from diagrams.aws.network import VPC
from diagrams.onprem.compute import Server
from diagrams.onprem.network import Internet
import tempfile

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
IMAGES_DIR = "extracted_images"
DIAGRAMS_DIR = "generated_diagrams"
os.makedirs(UPLOAD_DIR, exist_ok=True)
os.makedirs(IMAGES_DIR, exist_ok=True)
os.makedirs(DIAGRAMS_DIR, exist_ok=True)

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

def create_network_diagram(session_id, query):
    """Create a network diagram using matplotlib"""
    fig, ax = plt.subplots(figsize=(12, 8))
    
    # Create nodes
    nodes = ['Host H1', 'Router A', 'Router B', 'Router C', 'Host H2']
    positions = {
        'Host H1': (1, 4),
        'Router A': (3, 4),
        'Router B': (5, 4),
        'Router C': (3, 2),
        'Host H2': (7, 4)
    }
    
    # Draw nodes
    for node in nodes:
        x, y = positions[node]
        if 'Host' in node:
            ax.add_patch(patches.Rectangle((x-0.5, y-0.3), 1, 0.6, 
                                         facecolor='lightblue', edgecolor='black'))
        else:
            ax.add_patch(patches.Circle((x, y), 0.4, 
                                      facecolor='lightgreen', edgecolor='black'))
        ax.text(x, y, node, ha='center', va='center', fontsize=10, fontweight='bold')
    
    # Draw edges
    edges = [
        ('Host H1', 'Router A'),
        ('Router A', 'Router B'),
        ('Router B', 'Host H2'),
        ('Router A', 'Router C'),
        ('Router C', 'Router B')
    ]
    
    for edge in edges:
        start = positions[edge[0]]
        end = positions[edge[1]]
        ax.annotate('', xy=end, xytext=start,
                   arrowprops=dict(arrowstyle='->', color='red', lw=2))
    
    ax.set_xlim(0, 8)
    ax.set_ylim(1, 5)
    ax.set_aspect('equal')
    ax.axis('off')
    ax.set_title('Network Diagram', fontsize=16, fontweight='bold')
    
    # Save diagram
    diagram_path = os.path.join(DIAGRAMS_DIR, f"{session_id}_network_diagram.png")
    plt.savefig(diagram_path, dpi=300, bbox_inches='tight')
    plt.close()
    
    # Convert to base64
    with open(diagram_path, "rb") as img_file:
        img_data = img_file.read()
        base64_data = base64.b64encode(img_data).decode('utf-8')
    
    return {
        "filename": f"{session_id}_network_diagram.png",
        "path": diagram_path,
        "base64": base64_data
    }

def create_flowchart_diagram(session_id, query):
    """Create a flowchart diagram using matplotlib"""
    fig, ax = plt.subplots(figsize=(10, 8))
    
    # Define flowchart elements
    elements = [
        {'text': 'Start', 'pos': (5, 7), 'shape': 'rectangle'},
        {'text': 'Process', 'pos': (5, 5), 'shape': 'rectangle'},
        {'text': 'Decision', 'pos': (5, 3), 'shape': 'diamond'},
        {'text': 'End', 'pos': (5, 1), 'shape': 'rectangle'}
    ]
    
    # Draw elements
    for element in elements:
        x, y = element['pos']
        text = element['text']
        shape = element['shape']
        
        if shape == 'rectangle':
            ax.add_patch(patches.Rectangle((x-1, y-0.3), 2, 0.6, 
                                         facecolor='lightblue', edgecolor='black'))
        elif shape == 'diamond':
            diamond = patches.Polygon([(x, y+0.4), (x+0.8, y), (x, y-0.4), (x-0.8, y)],
                                    facecolor='lightyellow', edgecolor='black')
            ax.add_patch(diamond)
        
        ax.text(x, y, text, ha='center', va='center', fontsize=10, fontweight='bold')
    
    # Draw arrows
    arrows = [
        ((5, 6.7), (5, 5.3)),
        ((5, 4.7), (5, 3.3)),
        ((5, 2.7), (5, 1.3))
    ]
    
    for start, end in arrows:
        ax.annotate('', xy=end, xytext=start,
                   arrowprops=dict(arrowstyle='->', color='black', lw=2))
    
    ax.set_xlim(3, 7)
    ax.set_ylim(0, 8)
    ax.set_aspect('equal')
    ax.axis('off')
    ax.set_title('Flowchart', fontsize=16, fontweight='bold')
    
    # Save diagram
    diagram_path = os.path.join(DIAGRAMS_DIR, f"{session_id}_flowchart_diagram.png")
    plt.savefig(diagram_path, dpi=300, bbox_inches='tight')
    plt.close()
    
    # Convert to base64
    with open(diagram_path, "rb") as img_file:
        img_data = img_file.read()
        base64_data = base64.b64encode(img_data).decode('utf-8')
    
    return {
        "filename": f"{session_id}_flowchart_diagram.png",
        "path": diagram_path,
        "base64": base64_data
    }

def create_comparison_table(session_id, query):
    """Create a comparison table diagram using matplotlib"""
    fig, ax = plt.subplots(figsize=(12, 6))
    
    # Table data
    headers = ['Feature', 'Option A', 'Option B']
    data = [
        ['Speed', 'Fast', 'Faster'],
        ['Cost', 'Medium', 'Higher'],
        ['Quality', 'Good', 'Better'],
        ['Reliability', 'High', 'Very High']
    ]
    
    # Create table
    table = ax.table(cellText=data, colLabels=headers, 
                    cellLoc='center', loc='center',
                    colWidths=[0.3, 0.35, 0.35])
    
    # Style the table
    table.auto_set_font_size(False)
    table.set_fontsize(12)
    table.scale(1, 2)
    
    # Color header row
    for i in range(len(headers)):
        table[(0, i)].set_facecolor('#4f8cff')
        table[(0, i)].set_text_props(weight='bold', color='white')
    
    # Color data rows
    for i in range(len(data)):
        for j in range(len(data[i])):
            if i % 2 == 0:
                table[(i+1, j)].set_facecolor('#f0f0f0')
    
    ax.set_title('Comparison Table', fontsize=16, fontweight='bold', pad=20)
    ax.axis('off')
    
    # Save diagram
    diagram_path = os.path.join(DIAGRAMS_DIR, f"{session_id}_comparison_table.png")
    plt.savefig(diagram_path, dpi=300, bbox_inches='tight')
    plt.close()
    
    # Convert to base64
    with open(diagram_path, "rb") as img_file:
        img_data = img_file.read()
        base64_data = base64.b64encode(img_data).decode('utf-8')
    
    return {
        "filename": f"{session_id}_comparison_table.png",
        "path": diagram_path,
        "base64": base64_data
    }

def generate_visual_diagram(session_id, query, context):
    """Generate a visual diagram based on the query and context"""
    query_lower = query.lower()
    
    # Determine diagram type based on query
    if any(word in query_lower for word in ['network', 'routing', 'connection', 'node']):
        return create_network_diagram(session_id, query)
    elif any(word in query_lower for word in ['flow', 'process', 'step', 'workflow']):
        return create_flowchart_diagram(session_id, query)
    elif any(word in query_lower for word in ['compare', 'comparison', 'table', 'vs']):
        return create_comparison_table(session_id, query)
    else:
        # Default to network diagram
        return create_network_diagram(session_id, query)

def extract_images_from_pdf(pdf_path, session_id):
    """Extract images from PDF and store them with page references"""
    doc = fitz.open(pdf_path)
    images = []
    
    for page_num in range(len(doc)):
        page = doc[page_num]
        
        # Get image list from the page
        image_list = page.get_images()
        
        for img_index, img in enumerate(image_list):
            try:
                # Get the image
                xref = img[0]
                pix = fitz.Pixmap(doc, xref)
                
                if pix.n - pix.alpha < 4:  # GRAY or RGB
                    img_data = pix.tobytes("png")
                else:  # CMYK: convert to RGB first
                    pix1 = fitz.Pixmap(fitz.csRGB, pix)
                    img_data = pix1.tobytes("png")
                    pix1 = None
                
                # Save image to file
                img_filename = f"{session_id}_page_{page_num + 1}_img_{img_index + 1}.png"
                img_path = os.path.join(IMAGES_DIR, img_filename)
                
                with open(img_path, "wb") as img_file:
                    img_file.write(img_data)
                
                # Store image metadata
                image_info = {
                    "filename": img_filename,
                    "path": img_path,
                    "page": page_num + 1,
                    "session_id": session_id,
                    "base64": base64.b64encode(img_data).decode('utf-8')
                }
                images.append(image_info)
                
                pix = None
                
            except Exception as e:
                print(f"Error extracting image {img_index} from page {page_num + 1}: {e}")
                continue
    
    doc.close()
    return images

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

def detect_image_references(query):
    """Detect if the query is asking about images, diagrams, figures, etc."""
    image_keywords = [
        'image', 'images', 'diagram', 'diagrams', 'figure', 'figures', 
        'picture', 'pictures', 'photo', 'photos', 'chart', 'charts',
        'graph', 'graphs', 'visual', 'visuals', 'illustration', 'illustrations',
        'page', 'pages', 'drawing', 'drawings', 'plot', 'plots'
    ]
    
    query_lower = query.lower()
    return any(keyword in query_lower for keyword in image_keywords)

def analyze_query_context(query, session_images):
    """Analyze the query to determine which specific images are relevant"""
    query_lower = query.lower()
    relevant_images = []
    
    # Extract specific page numbers
    page_numbers = re.findall(r'page\s*(\d+)', query_lower)
    
    # Extract specific figure/diagram numbers
    figure_numbers = re.findall(r'(?:figure|diagram|chart)\s*(\d+)', query_lower)
    
    # Extract specific topics/keywords
    topic_keywords = []
    topics = ['network', 'routing', 'circuit', 'datagram', 'virtual', 'path', 'node', 'connection']
    for topic in topics:
        if topic in query_lower:
            topic_keywords.append(topic)
    
    # If specific page numbers mentioned, prioritize those
    if page_numbers:
        for page_num in page_numbers:
            page_images = [img for img in session_images if img['page'] == int(page_num)]
            relevant_images.extend(page_images)
    
    # If specific figure numbers mentioned, try to match (this would need OCR text analysis)
    elif figure_numbers:
        # For now, return images from pages that might contain the figure
        # In a more advanced implementation, you'd analyze the image content
        relevant_images = session_images[:3]  # Return first few images as fallback
    
    # If specific topics mentioned, try to find relevant images
    elif topic_keywords:
        # For now, return a subset of images
        # In a more advanced implementation, you'd analyze image content
        relevant_images = session_images[:2]
    
    # If asking about all images or general visual content
    elif any(word in query_lower for word in ['all', 'every', 'show me', 'display']):
        relevant_images = session_images
    
    # Default: return first few images if no specific criteria
    else:
        relevant_images = session_images[:2]
    
    return relevant_images

def find_relevant_images(query, session_images):
    """Find images relevant to the query based on page numbers and content"""
    relevant_images = []
    
    # Extract page numbers from query
    page_numbers = re.findall(r'page\s*(\d+)', query.lower())
    
    if page_numbers:
        # If specific page numbers mentioned, return images from those pages
        for page_num in page_numbers:
            page_images = [img for img in session_images if img['page'] == int(page_num)]
            relevant_images.extend(page_images)
    else:
        # Use more intelligent analysis
        relevant_images = analyze_query_context(query, session_images)
    
    return relevant_images

def generate_diagram_description(query, context):
    """Generate a description of what diagram should be created based on the query"""
    prompt = f"""
    Based on the following question and context, describe what type of diagram or visualization would be most helpful to answer this question.
    
    Question: {query}
    Context: {context}
    
    Provide a clear description of:
    1. What type of diagram would be most appropriate (flowchart, network diagram, comparison table, etc.)
    2. What elements should be included in the diagram
    3. How the diagram should be structured to answer the question
    
    Keep the description concise and actionable.
    """
    
    try:
        model = genai.GenerativeModel(GEMINI_MODEL)
        response = model.generate_content(prompt)
        return response.text
    except Exception as e:
        return f"Error generating diagram description: {e}"

@app.post("/upload")
async def upload_files(files: List[UploadFile] = File(...), session_id: str = Form(...)):
    if session_id not in sessions:
        sessions[session_id] = {
            "chunks": [], 
            "embeddings": None, 
            "faiss_index": None, 
            "docs": [],
            "images": []
        }
    
    all_chunks = []
    for file in files:
        file_path = os.path.join(UPLOAD_DIR, file.filename)
        with open(file_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)
        
        if file.filename.lower().endswith(".pdf"):
            text = extract_text_pdf(file_path)
            # Extract images from PDF
            images = extract_images_from_pdf(file_path, session_id)
            sessions[session_id]["images"].extend(images)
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
    
    return {
        "filenames": sessions[session_id]["docs"],
        "images_extracted": len(sessions[session_id]["images"])
    }

@app.post("/chat")
async def chat(query: str = Form(...), session_id: str = Form(...)):
    if session_id not in sessions or not sessions[session_id]["chunks"]:
        return {"response": "No documents uploaded for this session. Please upload some documents first before asking questions."}
    
    q_emb = embedder.encode([query], convert_to_numpy=True)
    D, I = sessions[session_id]["faiss_index"].search(q_emb, 3)
    context = "\n".join([sessions[session_id]["chunks"][i] for i in I[0]])
    
    # Check if query is asking about images
    is_image_query = detect_image_references(query)
    relevant_images = []
    diagram_description = ""
    
    if is_image_query and sessions[session_id]["images"]:
        relevant_images = find_relevant_images(query, sessions[session_id]["images"])
        
        # Generate diagram description for diagram-related queries
        if any(word in query.lower() for word in ['diagram', 'chart', 'graph', 'figure']):
            diagram_description = generate_diagram_description(query, context)
    
    # Build response with images if relevant
    response_data = {"answer": "", "images": [], "diagram_description": ""}
    
    # Enhanced prompt for diagram-related questions
    if is_image_query and relevant_images:
        prompt = (
            "You are an AI assistant specialized in analyzing technical diagrams and visual content. "
            "Use the following context to answer the question about the diagrams/figures. "
            "Be specific about what you see in the diagrams and how they relate to the question. "
            "If the question asks about creating or generating a diagram, provide clear guidance on what should be included. "
            "Format your answer in markdown with well-structured paragraphs.\n\n"
            f"Context:\n{context}\n\n"
            f"Question: {query}\n"
            "Answer:"
        )
    else:
        prompt = (
            "You are an AI assistant. Use the following context to answer the question clearly and concisely. "
            "Format your answer in markdown with well-structured paragraphs, and use bullet points or numbered lists if helpful. "
            "Do not repeat the context. Be direct and helpful.\n\n"
            f"Context:\n{context}\n\n"
            f"Question: {query}\n"
            "Answer:"
        )
    
    try:
        print(f"Debug: Sending prompt to Gemini: {prompt[:200]}...")
        answer = ask_gemini(prompt)
        print(f"Debug: Gemini response: {answer[:200]}...")
        response_data["answer"] = answer
        
        # Add image information to response if relevant
        if relevant_images:
            response_data["images"] = [
                {
                    "filename": img["filename"],
                    "page": img["page"],
                    "base64": img["base64"]
                }
                for img in relevant_images
            ]
            
            # Add image references to the answer
            if relevant_images:
                image_refs = []
                for img in relevant_images:
                    image_refs.append(f"![Image from page {img['page']}](data:image/png;base64,{img['base64']})")
                
                response_data["answer"] += "\n\n**Relevant Images:**\n" + "\n".join(image_refs)
        
        # Add diagram description if generated
        if diagram_description:
            response_data["diagram_description"] = diagram_description
            response_data["answer"] += f"\n\n**Suggested Diagram Description:**\n{diagram_description}"
    
    except Exception as e:
        print(f"Debug: Error in chat endpoint: {e}")
        response_data["answer"] = f"I apologize, but I encountered an error while processing your request. Please try again or check if you have uploaded documents. Error: {e}"
    
    return {"response": response_data["answer"], "images": response_data["images"], "diagram_description": response_data["diagram_description"]}

@app.post("/generate-diagram")
async def generate_diagram(query: str = Form(...), session_id: str = Form(...)):
    """Generate a visual diagram based on the query"""
    if session_id not in sessions or not sessions[session_id]["chunks"]:
        return {"error": "No documents uploaded for this session."}
    
    q_emb = embedder.encode([query], convert_to_numpy=True)
    D, I = sessions[session_id]["faiss_index"].search(q_emb, 5)
    context = "\n".join([sessions[session_id]["chunks"][i] for i in I[0]])
    
    try:
        # Generate visual diagram
        diagram_data = generate_visual_diagram(session_id, query, context)
        
        # Generate description using AI
        description_prompt = f"""
        Based on the following question and context, provide a brief explanation of the generated diagram.
        
        Question: {query}
        Context: {context}
        
        Explain what the diagram shows and how it relates to the question. Keep it concise and informative.
        """
        
        model = genai.GenerativeModel(GEMINI_MODEL)
        description_response = model.generate_content(description_prompt)
        description = description_response.text
        
        return {
            "diagram": diagram_data,
            "description": description,
            "query": query
        }
    except Exception as e:
        return {"error": f"Error generating diagram: {e}"}

def generate_ascii_diagram(query, context):
    """Generate a simple ASCII diagram based on the query"""
    query_lower = query.lower()
    
    if 'network' in query_lower or 'routing' in query_lower:
        return """
    Network Diagram:
    ┌─────────┐    ┌─────────┐    ┌─────────┐
    │  Host   │────│ Router  │────│  Host   │
    │   H1    │    │    A    │    │   H2    │
    └─────────┘    └─────────┘    └─────────┘
         │              │              │
         └──────────────┼──────────────┘
                        │
                   ┌─────────┐
                   │ Router  │
                   │    B    │
                   └─────────┘
        """
    elif 'flow' in query_lower or 'process' in query_lower:
        return """
    Flowchart:
    ┌─────────┐
    │  Start  │
    └────┬────┘
         │
    ┌────▼────┐
    │ Process │
    └────┬────┘
         │
    ┌────▼────┐
    │  End    │
    └─────────┘
        """
    elif 'comparison' in query_lower or 'table' in query_lower:
        return """
    Comparison Table:
    ┌─────────────┬─────────────┬─────────────┐
    │   Feature   │   Option A  │   Option B  │
    ├─────────────┼─────────────┼─────────────┤
    │   Speed     │     Fast    │    Faster   │
    │   Cost      │    Medium   │    Higher   │
    │   Quality   │     Good    │   Better    │
    └─────────────┴─────────────┴─────────────┘
        """
    else:
        return """
    Generic Diagram:
    ┌─────────┐    ┌─────────┐
    │ Input   │───▶│ Process │───▶│ Output  │
    └─────────┘    └─────────┘    └─────────┘
    """

@app.get("/image/{session_id}/{filename}")
async def get_image(session_id: str, filename: str):
    """Serve extracted images"""
    image_path = os.path.join(IMAGES_DIR, filename)
    if os.path.exists(image_path):
        return FileResponse(image_path, media_type="image/png")
    else:
        return JSONResponse({"error": "Image not found"}, status_code=404)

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
                <li><code>GET /image/{session_id}/{filename}</code> - Serve extracted images</li>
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
