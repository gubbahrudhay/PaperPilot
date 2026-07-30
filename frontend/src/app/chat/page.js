'use client';

import { useState, useRef, useEffect } from 'react';

const API = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000/api/v1';

export default function ChatPage() {
  const [messages, setMessages] = useState([
    {
      role: 'assistant',
      content: 'Hello! I\'m your research assistant. Ask me anything about your papers, concepts, or research topics.',
      sources: [],
      concepts: []
    }
  ]);
  const [inputValue, setInputValue] = useState('');
  const [loading, setLoading] = useState(false);
  const [reasoningStages, setReasoningStages] = useState([]);
  const messagesEndRef = useRef(null);

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  };

  useEffect(() => {
    scrollToBottom();
  }, [messages, loading, reasoningStages]);

  const stages = [
    { label: 'Retrieving Memories', delay: 400 },
    { label: 'Searching Knowledge Graph', delay: 800 },
    { label: 'Retrieving Papers', delay: 1200 },
    { label: 'Generating Response', delay: 1600 },
  ];

  const handleSubmit = async (e) => {
    e.preventDefault();
    const query = inputValue.trim();
    if (!query || loading) return;

    setInputValue('');
    setLoading(true);
    setReasoningStages([]);

    setMessages(prev => [...prev, { role: 'user', content: query }]);

    // Simulate reasoning progression
    stages.forEach((stage) => {
      setTimeout(() => {
        setReasoningStages(prev => [...prev, stage.label]);
      }, stage.delay);
    });

    try {
      const chatHistory = messages.filter((_, i) => i > 0).map(m => ({ role: m.role, content: m.content }));

      const res = await fetch(`${API}/mentor/chat`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ question: query, history: chatHistory })
      });

      if (!res.ok) throw new Error('Chat request failed');
      const data = await res.json();

      setMessages(prev => [...prev, {
        role: 'assistant',
        content: data.response || data.answer || data.message || 'No response received.',
        sources: data.sources || [],
        concepts: data.concepts || data.related_concepts || [],
        papers: data.relevant_papers || []
      }]);
    } catch (err) {
      setMessages(prev => [...prev, {
        role: 'assistant',
        content: 'Sorry, I couldn\'t process your request. Please check that the backend is running.',
        sources: [],
        concepts: []
      }]);
    } finally {
      setLoading(false);
      setReasoningStages([]);
    }
  };

  return (
    <div style={{ display: 'flex', flexDirection: 'column', height: 'calc(100vh - 2rem)', maxHeight: '100%' }}>
      <h1 style={{ fontSize: '1.5rem', fontWeight: 700, color: 'var(--text-primary)', marginBottom: '1rem', letterSpacing: '-0.5px' }}>
        Research Chat
      </h1>

      {/* Messages */}
      <div style={{
        flex: 1,
        overflowY: 'auto',
        display: 'flex',
        flexDirection: 'column',
        gap: '1rem',
        paddingBottom: '1rem'
      }}>
        {messages.map((msg, idx) => (
          <div key={idx} style={{
            padding: '1rem',
            borderRadius: '12px',
            background: msg.role === 'user' ? 'rgba(0, 117, 222, 0.06)' : 'var(--bg-secondary)',
            border: '1px solid var(--border-subtle)',
            maxWidth: '85%',
            alignSelf: msg.role === 'user' ? 'flex-end' : 'flex-start'
          }}>
            <div style={{ fontSize: '0.85rem', color: 'var(--text-primary)', lineHeight: 1.6, whiteSpace: 'pre-wrap' }}>
              {msg.content}
            </div>

            {/* Sources */}
            {msg.sources && msg.sources.length > 0 && (
              <div style={{ marginTop: '0.75rem', display: 'flex', flexWrap: 'wrap', gap: '0.35rem', alignItems: 'center' }}>
                <span style={{ fontSize: '0.7rem', color: 'var(--text-tertiary)', fontWeight: 600, textTransform: 'uppercase', letterSpacing: '0.04em' }}>Sources </span>
                {msg.sources.map((src, i) => (
                  <span key={i} style={{ fontSize: '0.7rem', padding: '2px 8px', borderRadius: '999px', background: 'rgba(0, 117, 222, 0.08)', color: 'var(--accent-blue)', fontWeight: 600 }}>
                    {src}
                  </span>
                ))}
              </div>
            )}

            {/* Related Concepts */}
            {msg.concepts && msg.concepts.length > 0 && (
              <div style={{ marginTop: '0.5rem', display: 'flex', flexWrap: 'wrap', gap: '0.35rem', alignItems: 'center' }}>
                <span style={{ fontSize: '0.7rem', color: 'var(--text-tertiary)', fontWeight: 600, textTransform: 'uppercase', letterSpacing: '0.04em', marginRight: '0.25rem' }}>Related Concepts </span>
                {msg.concepts.map((c, i) => (
                  <span key={i} style={{ fontSize: '0.7rem', padding: '2px 8px', borderRadius: '999px', background: 'rgba(26, 174, 57, 0.08)', color: 'var(--accent-emerald)', fontWeight: 600 }}>
                    {c}
                  </span>
                ))}
              </div>
            )}
          </div>
        ))}

        {/* Reasoning stages */}
        {loading && (
          <div style={{
            padding: '1rem',
            borderRadius: '12px',
            background: 'var(--bg-secondary)',
            border: '1px solid var(--border-subtle)',
            alignSelf: 'flex-start',
            display: 'flex',
            flexDirection: 'column',
            gap: '0.4rem'
          }}>
            {stages.map((stage, idx) => {
              const done = reasoningStages.includes(stage.label);
              const current = !done && reasoningStages.length === idx;
              return (
                <div key={idx} style={{
                  display: 'flex',
                  alignItems: 'center',
                  gap: '0.5rem',
                  fontSize: '0.8rem',
                  color: done ? 'var(--accent-emerald)' : current ? 'var(--text-primary)' : 'var(--text-tertiary)',
                  transition: 'color 0.3s ease'
                }}>
                  {done ? <span>✓</span> : current ? <span className="spinner" style={{ width: '12px', height: '12px', borderWidth: '2px' }} /> : <span style={{ opacity: 0.3 }}>○</span>}
                  <span>{stage.label}</span>
                </div>
              );
            })}
          </div>
        )}

        <div ref={messagesEndRef} />
      </div>

      {/* Input */}
      <form onSubmit={handleSubmit} style={{
        display: 'flex',
        gap: '0.75rem',
        borderTop: '1px solid var(--border-subtle)',
        paddingTop: '1rem'
      }}>
        <input
          type="text"
          value={inputValue}
          onChange={e => setInputValue(e.target.value)}
          placeholder="Ask about your research..."
          disabled={loading}
          style={{
            flex: 1,
            padding: '0.75rem 1rem',
            fontSize: '0.85rem',
            borderRadius: '12px',
            border: '1px solid var(--border-subtle)',
            background: 'var(--bg-secondary)',
            color: 'var(--text-primary)',
            outline: 'none'
          }}
        />
        <button
          type="submit"
          className="btn btn-primary"
          disabled={loading || !inputValue.trim()}
          style={{ borderRadius: '12px', padding: '0.75rem 1.5rem', fontSize: '0.85rem' }}
        >
          Send
        </button>
      </form>
    </div>
  );
}
