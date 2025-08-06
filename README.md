# 🤖 RAG Chatbot with Document Analysis

A powerful Retrieval-Augmented Generation (RAG) chatbot that can analyze uploaded documents, answer questions, generate summaries, and create diagrams. Built with FastAPI backend and React frontend.

## ✨ Features

- **📄 Document Upload**: Support for PDF, DOCX, and TXT files
- **💬 Intelligent Chat**: Ask questions about uploaded documents
- **📊 Document Summarization**: Generate comprehensive summaries
- **🎨 Diagram Generation**: Create visual diagrams from queries
- **🔍 Image Analysis**: Extract and analyze images from PDFs
- **🎯 Semantic Search**: Advanced vector search using FAISS
- **🤖 AI-Powered**: Powered by Google Gemini AI
- **📱 Responsive Design**: Modern UI that works on all devices

## 🏗️ Architecture

```
ibm__project/
├── backend/                 # FastAPI Backend
│   ├── main.py             # Main server file
│   ├── requirements.txt    # Python dependencies
│   ├── uploaded_docs/      # Uploaded documents
│   ├── extracted_images/   # Extracted images from PDFs
│   └── generated_diagrams/ # Generated diagrams
├── frontend/               # React Frontend
│   ├── src/
│   │   ├── App.js         # Main React component
│   │   └── App.css        # Styling
│   ├── package.json       # Node.js dependencies
│   └── public/            # Static files
└── README.md              # This file
```

## 🚀 Quick Start

### Prerequisites

- Python 3.8+
- Node.js 16+
- Google Gemini API Key

### 1. Clone the Repository

```bash
git clone <your-repo-url>
cd ibm__project
```

### 2. Backend Setup

```bash
cd backend

# Install Python dependencies
pip install -r requirements.txt

# Set your Google Gemini API key
export GOOGLE_API_KEY="your-api-key-here"
# On Windows:
# set GOOGLE_API_KEY=your-api-key-here

# Start the backend server
python main.py
```

The backend will run on `http://localhost:8000`

### 3. Frontend Setup

```bash
cd frontend

# Install Node.js dependencies
npm install

# Start the React development server
npm start
```

The frontend will run on `http://localhost:3000`

## 🔧 Configuration

### Environment Variables

Create a `.env` file in the backend directory:

```env
GOOGLE_API_KEY=your-google-gemini-api-key
```

### API Key Setup

1. Go to [Google AI Studio](https://makersuite.google.com/app/apikey)
2. Create a new API key
3. Set it as an environment variable or replace the placeholder in `main.py`

## 📖 Usage Guide

### 1. Upload Documents

1. Click "Choose Files" in the sidebar
2. Select PDF, DOCX, or TXT files
3. Click "Upload Files"
4. Wait for processing confirmation

### 2. Ask Questions

1. Type your question in the chat input
2. Press Enter or click "Send"
3. Get AI-powered responses based on your documents

### 3. Generate Summaries

1. Click "📋 Summarize Document" in the sidebar
2. Get a comprehensive summary of uploaded content

### 4. Create Diagrams

1. Type a diagram-related question
2. Click "Generate Diagram" button
3. Get visual representations of concepts

## 🛠️ API Endpoints

### Backend API (FastAPI)

- `POST /upload` - Upload documents
- `POST /chat` - Send chat messages
- `POST /summarize` - Generate document summaries
- `POST /generate-diagram` - Create diagrams
- `GET /image/{session_id}/{filename}` - Get images

### Frontend Routes

- `/` - Main chat interface
- All routes handled by React Router

## 🧰 Technologies Used

### Backend
- **FastAPI** - Modern web framework
- **PyMuPDF** - PDF processing
- **python-docx** - DOCX processing
- **sentence-transformers** - Text embeddings
- **FAISS** - Vector similarity search
- **Google Gemini AI** - Language model
- **Pillow** - Image processing
- **matplotlib** - Diagram generation

### Frontend
- **React** - UI framework
- **Axios** - HTTP client
- **react-markdown** - Markdown rendering
- **CSS3** - Styling with modern features

## 🔍 Troubleshooting

### Common Issues

1. **"No documents uploaded"**
   - Upload documents first before asking questions

2. **"API key not set"**
   - Set your Google Gemini API key as environment variable

3. **"Connection refused"**
   - Make sure backend is running on port 8000
   - Check if frontend is running on port 3000

4. **"Module not found"**
   - Run `pip install -r requirements.txt` in backend directory
   - Run `npm install` in frontend directory

### Debug Mode

Enable debug logging by adding to `main.py`:

```python
import logging
logging.basicConfig(level=logging.DEBUG)
```

## 📁 Project Structure

```
backend/
├── main.py                 # FastAPI application
├── requirements.txt        # Python dependencies
├── uploaded_docs/         # User uploaded documents
├── extracted_images/      # Images extracted from PDFs
└── generated_diagrams/    # Generated visual diagrams

frontend/
├── src/
│   ├── App.js            # Main React component
│   ├── App.css           # Styling
│   └── index.js          # React entry point
├── public/
│   └── index.html        # HTML template
└── package.json          # Node.js dependencies
```

## 🚀 Deployment

### Local Development

```bash
# Terminal 1 - Backend
cd backend
python main.py

# Terminal 2 - Frontend
cd frontend
npm start
```

### Production Deployment

1. **Backend**: Deploy to cloud platform (Heroku, AWS, etc.)
2. **Frontend**: Build and deploy to static hosting
3. **Environment**: Set production API keys

```bash
# Build frontend for production
cd frontend
npm run build
```

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Test thoroughly
5. Submit a pull request

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 🙏 Acknowledgments

- Google Gemini AI for language model capabilities
- FastAPI for the excellent web framework
- React community for the frontend framework
- All open-source contributors

## 📞 Support

If you encounter any issues:

1. Check the troubleshooting section
2. Review the logs in the terminal
3. Ensure all dependencies are installed
4. Verify API keys are set correctly

---

**Happy Chatting! 🤖✨**
