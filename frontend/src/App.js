import React, { useState, useEffect, useRef } from 'react';
import axios from 'axios';
import ReactMarkdown from 'react-markdown';
import './App.css';

function App() {
  const [messages, setMessages] = useState([]);
  const [inputText, setInputText] = useState('');
  const [isLoading, setIsLoading] = useState(false);
  const [sessionId, setSessionId] = useState('');
  const [uploadedFiles, setUploadedFiles] = useState([]);
  const [isUploading, setIsUploading] = useState(false);
  const [isSummarizing, setIsSummarizing] = useState(false);
  const fileInputRef = useRef(null);
  const chatBoxRef = useRef(null);

  useEffect(() => {
    // Initialize session ID
    const storedSessionId = localStorage.getItem('sessionId') || 
      Math.random().toString(36).substring(2);
    setSessionId(storedSessionId);
    localStorage.setItem('sessionId', storedSessionId);
  }, []);

  useEffect(() => {
    // Auto-scroll to bottom when new messages arrive
    if (chatBoxRef.current) {
      chatBoxRef.current.scrollTop = chatBoxRef.current.scrollHeight;
    }
  }, [messages]);

  const addMessage = (sender, text, isMarkdown = false) => {
    setMessages(prev => [...prev, { sender, text, isMarkdown, timestamp: new Date() }]);
  };

  const uploadFiles = async () => {
    const files = fileInputRef.current?.files;
    if (!files || files.length === 0) {
      alert('Please select files first');
      return;
    }

    setIsUploading(true);
    const formData = new FormData();
    
    for (let file of files) {
      formData.append('files', file);
    }
    formData.append('session_id', sessionId);

    try {
      const response = await axios.post('http://localhost:8000/upload', formData);
      addMessage('bot', `Files uploaded successfully! Processed ${response.data.num_chunks} chunks.`);
      setUploadedFiles(prev => [...prev, ...Array.from(files).map(f => f.name)]);
    } catch (error) {
      addMessage('bot', `Error uploading files: ${error.response?.data?.detail || error.message}`);
    } finally {
      setIsUploading(false);
      if (fileInputRef.current) {
        fileInputRef.current.value = '';
      }
    }
  };

  const sendMessage = async () => {
    if (!inputText.trim()) return;

    const userMessage = inputText;
    setInputText('');
    addMessage('user', userMessage);
    setIsLoading(true);

    try {
      const formData = new FormData();
      formData.append('query', userMessage);
      formData.append('session_id', sessionId);

      const response = await axios.post('http://localhost:8000/chat', formData);
      addMessage('bot', response.data.response, true);
    } catch (error) {
      addMessage('bot', `Error: ${error.response?.data?.detail || error.message}`);
    } finally {
      setIsLoading(false);
    }
  };

  const generateDiagram = async () => {
    if (!inputText.trim()) {
      alert('Please enter a query for diagram generation');
      return;
    }

    setIsLoading(true);
    try {
      const formData = new FormData();
      formData.append('query', inputText);
      formData.append('session_id', sessionId);

      const response = await axios.post('http://localhost:8000/generate-diagram', formData);
      addMessage('bot', response.data.diagram, true);
    } catch (error) {
      addMessage('bot', `Error generating diagram: ${error.response?.data?.detail || error.message}`);
    } finally {
      setIsLoading(false);
    }
  };

  const summarizeDocument = async () => {
    setIsSummarizing(true);
    try {
      const formData = new FormData();
      formData.append('session_id', sessionId);

      const response = await axios.post('http://localhost:8000/summarize', formData);
      addMessage('bot', `**Document Summary:**\n\n${response.data.summary}`, true);
    } catch (error) {
      addMessage('bot', `Error generating summary: ${error.response?.data?.detail || error.message}`);
    } finally {
      setIsSummarizing(false);
    }
  };

  const handleKeyPress = (e) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      sendMessage();
    }
  };

  const clearChat = () => {
    setMessages([]);
  };

  return (
    <div className="app">
      <div className="header">
        <h1>🤖 RAG Chatbot</h1>
        <p>Upload documents and ask questions to get intelligent responses</p>
      </div>

      <div className="main-container">
        <div className="sidebar">
          <div className="upload-section">
            <h3>📁 Upload Documents</h3>
            <input
              type="file"
              ref={fileInputRef}
              multiple
              accept=".pdf,.docx,.txt"
              className="file-input"
            />
            <button 
              onClick={uploadFiles}
              disabled={isUploading}
              className="upload-btn"
            >
              {isUploading ? 'Uploading...' : 'Upload Files'}
            </button>
            
            {uploadedFiles.length > 0 && (
              <div className="uploaded-files">
                <h4>Uploaded Files:</h4>
                <ul>
                  {uploadedFiles.map((file, index) => (
                    <li key={index}>{file}</li>
                  ))}
                </ul>
              </div>
            )}
          </div>

          <div className="actions-section">
            <button 
              onClick={summarizeDocument}
              disabled={isSummarizing}
              className="action-btn"
            >
              {isSummarizing ? 'Generating...' : '📋 Summarize Document'}
            </button>
            <button onClick={clearChat} className="action-btn clear-btn">
              🗑️ Clear Chat
            </button>
          </div>
        </div>

        <div className="chat-container">
          <div className="chat-box" ref={chatBoxRef}>
            {messages.length === 0 ? (
              <div className="welcome-message">
                <h3>Welcome to RAG Chatbot!</h3>
                <p>👆 Upload some documents first, then start asking questions.</p>
                <p>💡 You can ask questions about your documents, request summaries, or generate diagrams.</p>
              </div>
            ) : (
              messages.map((message, index) => (
                <div key={index} className={`message ${message.sender}`}>
                  <div className="message-header">
                    <span className="sender">
                      {message.sender === 'user' ? '👤 You' : '🤖 Assistant'}
                    </span>
                    <span className="timestamp">
                      {message.timestamp.toLocaleTimeString()}
                    </span>
                  </div>
                  <div className="message-content">
                    {message.isMarkdown ? (
                      <ReactMarkdown>{message.text}</ReactMarkdown>
                    ) : (
                      <p>{message.text}</p>
                    )}
                  </div>
                </div>
              ))
            )}
            {isLoading && (
              <div className="message bot">
                <div className="message-header">
                  <span className="sender">🤖 Assistant</span>
                </div>
                <div className="message-content">
                  <div className="loading-dots">
                    <span></span>
                    <span></span>
                    <span></span>
                  </div>
                </div>
              </div>
            )}
          </div>

          <div className="input-section">
            <div className="input-container">
              <textarea
                value={inputText}
                onChange={(e) => setInputText(e.target.value)}
                onKeyPress={handleKeyPress}
                placeholder="Ask a question about your documents..."
                className="message-input"
                rows="3"
              />
              <div className="input-buttons">
                <button 
                  onClick={sendMessage}
                  disabled={isLoading || !inputText.trim()}
                  className="send-btn"
                >
                  Send
                </button>
                <button 
                  onClick={generateDiagram}
                  disabled={isLoading || !inputText.trim()}
                  className="diagram-btn"
                >
                  Generate Diagram
                </button>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}

export default App;
