import React, { useState, useRef } from 'react';
import axios from 'axios';
import ReactMarkdown from 'react-markdown'; // For rendering markdown in bot responses


function App() {
  const [files, setFiles] = useState([]);
  const [sessionId, setSessionId] = useState(() => Math.random().toString(36).substring(2));
  const [chat, setChat] = useState([]);
  const [history, setHistory] = useState([]); // Store previous chats
  const [question, setQuestion] = useState('');
  const [summary, setSummary] = useState('');
  const [error, setError] = useState('');
  const [loading, setLoading] = useState(false);
  const [uploading, setUploading] = useState(false);
  const fileInputRef = useRef();
  const chatEndRef = useRef(null);

  // Scroll to bottom of chat when new message arrives
  React.useEffect(() => {
    if (chatEndRef.current) {
      chatEndRef.current.scrollIntoView({ behavior: 'smooth' });
    }
  }, [chat]);

  // Handle file selection
  const handleFileChange = (e) => {
    setFiles([...e.target.files]);
  };

  // Upload selected files
  const handleUpload = async () => {
    setError('');
    setUploading(true);
    // Store current chat in history if not empty
    if (chat.length > 0) {
      setHistory(prev => [{ chat, summary, timestamp: new Date().toLocaleString() }, ...prev]);
      setChat([]);
      setSummary('');
    }
    // Generate and use a new session id for new upload
    const newSessionId = Math.random().toString(36).substring(2);
    setSessionId(newSessionId);
    const formData = new FormData();
    for (let file of files) {
      formData.append('files', file);
    }
    formData.append('session_id', newSessionId); // Use the new sessionId for upload!
    try {
      await axios.post('http://localhost:8000/upload', formData);
      alert('Files uploaded!');
    } catch (e) {
      setError('Upload failed.');
    }
    setUploading(false);
  };

  // Send a chat question
  const handleSend = async () => {
    setError('');
    setLoading(true);
    setChat([...chat, { sender: 'user', text: question }]);
    const formData = new FormData();
    formData.append('query', question);
    formData.append('session_id', sessionId);
    try {
      const res = await axios.post('http://localhost:8000/chat', formData);
      setChat((prev) => [...prev, { sender: 'bot', text: res.data.answer }]);
    } catch (e) {
      setChat((prev) => [...prev, { sender: 'bot', text: 'Error: Could not get answer.' }]);
    }
    setQuestion('');
    setLoading(false);
  };

  // Summarize uploaded docs
  const handleSummarize = async () => {
    setError('');
    setLoading(true);
    const formData = new FormData();
    formData.append('session_id', sessionId);
    try {
      const res = await axios.post('http://localhost:8000/summarize', formData);
      setSummary(res.data.summary);
    } catch (e) {
      setSummary('Error: Could not get summary.');
    }
    setLoading(false);
  };

  // Modern styles
  const styles = {
    container: {
      maxWidth: 600,
      margin: '40px auto',
      fontFamily: 'Inter, Segoe UI, Arial, sans-serif',
      background: '#f4f6fb',
      borderRadius: 16,
      boxShadow: '0 4px 24px rgba(0,0,0,0.08)',
      padding: 0,
      overflow: 'hidden',
    },
    header: {
      background: 'linear-gradient(90deg, #4f8cff 0%, #6f6fff 100%)',
      color: 'white',
      padding: '24px 32px',
      fontSize: 28,
      fontWeight: 700,
      letterSpacing: 1,
      borderBottom: '1px solid #e0e7ef',
      textAlign: 'center',
    },
    uploadArea: {
      display: 'flex',
      alignItems: 'center',
      gap: 12,
      padding: '20px 32px 10px 32px',
      background: '#eaf0fb',
      borderBottom: '1px solid #e0e7ef',
    },
    fileInput: {
      flex: 1,
      padding: 8,
      border: '1px solid #bfc9da',
      borderRadius: 6,
      background: '#fff',
      fontSize: 15,
    },
    uploadBtn: {
      padding: '8px 18px',
      background: uploading ? '#bfc9da' : '#4f8cff',
      color: 'white',
      border: 'none',
      borderRadius: 6,
      fontWeight: 600,
      cursor: uploading ? 'not-allowed' : 'pointer',
      transition: 'background 0.2s',
    },
    chatArea: {
      background: '#f9faff',
      minHeight: 320,
      maxHeight: 350,
      overflowY: 'auto',
      padding: '24px 32px 24px 32px',
      display: 'flex',
      flexDirection: 'column',
      gap: 16,
      borderBottom: '1px solid #e0e7ef',
    },
    bubbleUser: {
      alignSelf: 'flex-end',
      background: 'linear-gradient(90deg, #4f8cff 0%, #6f6fff 100%)',
      color: 'white',
      padding: '12px 18px',
      borderRadius: '18px 18px 4px 18px',
      maxWidth: '80%',
      fontSize: 16,
      boxShadow: '0 2px 8px rgba(79,140,255,0.08)',
    },
    bubbleBot: {
      alignSelf: 'flex-start',
      background: '#fff',
      color: '#222',
      padding: '12px 18px',
      borderRadius: '18px 18px 18px 4px',
      maxWidth: '80%',
      fontSize: 16,
      boxShadow: '0 2px 8px rgba(111,111,255,0.08)',
      border: '1px solid #e0e7ef',
    },
    inputRow: {
      display: 'flex',
      gap: 10,
      padding: '18px 32px',
      background: '#f4f6fb',
      borderBottom: '1px solid #e0e7ef',
    },
    input: {
      flex: 1,
      padding: 12,
      border: '1px solid #bfc9da',
      borderRadius: 8,
      fontSize: 16,
      outline: 'none',
      transition: 'border 0.2s',
    },
    sendBtn: {
      padding: '12px 24px',
      background: loading ? '#bfc9da' : '#4f8cff',
      color: 'white',
      border: 'none',
      borderRadius: 8,
      fontWeight: 600,
      cursor: loading ? 'not-allowed' : 'pointer',
      fontSize: 16,
      transition: 'background 0.2s',
    },
    summaryArea: {
      padding: '24px 32px',
      background: '#f9faff',
      minHeight: 60,
    },
    summarizeBtn: {
      padding: '10px 22px',
      background: loading ? '#bfc9da' : '#6f6fff',
      color: 'white',
      border: 'none',
      borderRadius: 8,
      fontWeight: 600,
      cursor: loading ? 'not-allowed' : 'pointer',
      fontSize: 16,
      marginBottom: 10,
      transition: 'background 0.2s',
    },
    error: {
      color: 'red',
      margin: '10px 32px 0 32px',
      fontWeight: 500,
    },
    spinner: {
      display: 'inline-block',
      width: 22,
      height: 22,
      border: '3px solid #e0e7ef',
      borderTop: '3px solid #4f8cff',
      borderRadius: '50%',
      animation: 'spin 1s linear infinite',
      marginLeft: 10,
      verticalAlign: 'middle',
    },
    '@keyframes spin': {
      to: { transform: 'rotate(360deg)' },
    },
    historyArea: {
      padding: '18px 32px',
      background: '#f4f6fb',
      borderTop: '1px solid #e0e7ef',
      fontSize: 15,
    },
    historyTitle: {
      fontWeight: 700,
      marginBottom: 8,
      color: '#4f8cff',
    },
    historyCard: {
      background: '#fff',
      borderRadius: 8,
      boxShadow: '0 1px 4px rgba(0,0,0,0.03)',
      marginBottom: 16,
      padding: 14,
      border: '1px solid #e0e7ef',
    },
    historyTimestamp: {
      fontSize: 12,
      color: '#888',
      marginBottom: 6,
    },
  };

  return (
    <div style={styles.container}>
      <div style={styles.header}>AutoSummQnA</div>
      {error && <div style={styles.error}>{error}</div>}
      <div style={styles.uploadArea}>
        <input type="file" multiple accept=".pdf,.docx" ref={fileInputRef} onChange={handleFileChange} style={styles.fileInput} />
        <button onClick={handleUpload} disabled={!files.length || uploading} style={styles.uploadBtn}>
          {uploading ? 'Uploading...' : 'Upload'}
        </button>
      </div>
      <div style={styles.chatArea}>
        {chat.map((msg, idx) => (
          <div
            key={idx}
            style={msg.sender === 'user' ? styles.bubbleUser : styles.bubbleBot}
          >
            <b>{msg.sender === 'user' ? 'You' : 'Bot'}:</b>{' '}
            {msg.sender === 'bot' ? (
              <ReactMarkdown>{msg.text}</ReactMarkdown>
            ) : (
              msg.text
            )}
          </div>
        ))}
        <div ref={chatEndRef} />
      </div>
      <div style={styles.inputRow}>
        <input
          style={styles.input}
          value={question}
          onChange={e => setQuestion(e.target.value)}
          onKeyDown={e => e.key === 'Enter' && handleSend()}
          placeholder="Ask a question about your document..."
          disabled={loading}
        />
        <button onClick={handleSend} disabled={!question || loading} style={styles.sendBtn}>
          {loading ? 'Sending...' : 'Send'}
          {loading && <span style={styles.spinner} />}
        </button>
      </div>
      <div style={styles.summaryArea}>
        <button onClick={handleSummarize} style={styles.summarizeBtn} disabled={loading}>
          {loading ? 'Summarizing...' : 'Summarize Document(s)'}
          {loading && <span style={styles.spinner} />}
        </button>
        {summary && <div style={{ marginTop: 10, background: '#fff', padding: 16, borderRadius: 8, boxShadow: '0 1px 4px rgba(0,0,0,0.03)' }}><b>Summary:</b> <ReactMarkdown>{summary}</ReactMarkdown></div>}
      </div>
      {/* Chat History Section */}
      {history.length > 0 && (
        <div style={styles.historyArea}>
          <div style={styles.historyTitle}>Previous Chat History</div>
          {history.map((h, i) => (
            <div key={i} style={styles.historyCard}>
              <div style={styles.historyTimestamp}>{h.timestamp}</div>
              {h.chat.map((msg, idx) => (
                <div key={idx} style={msg.sender === 'user' ? styles.bubbleUser : styles.bubbleBot}>
                  <b>{msg.sender === 'user' ? 'You' : 'Bot'}:</b>{' '}
                  {msg.sender === 'bot' ? (
                    <ReactMarkdown>{msg.text}</ReactMarkdown>
                  ) : (
                    msg.text
                  )}
                </div>
              ))}
              {h.summary && <div style={{ marginTop: 10 }}><b>Summary:</b> <ReactMarkdown>{h.summary}</ReactMarkdown></div>}
            </div>
          ))}
        </div>
      )}
    </div>
  );
}

export default App;
