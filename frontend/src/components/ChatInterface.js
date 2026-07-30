'use client';

import { useState, useRef, useEffect } from 'react';
import { chatWithPaper } from '@/lib/api';

export default function ChatInterface({ paperId, provider }) {
  const [messages, setMessages] = useState([
    {
      role: 'assistant',
      content: 'Hello! I am your research assistant. Ask me anything about this paper — its methodology, results, or specific equations.',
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

    // Append user message
    const userMsg = { role: 'user', content: query };
    setMessages(prev => [...prev, userMsg]);

    // Simulate reasoning stage progression
    stages.forEach((stage, idx) => {
      setTimeout(() => {
        setReasoningStages(prev => [...prev, stage.label]);
      }, stage.delay);
    });

    try {
      // Map current messages to history format required by backend
      const chatHistory = messages
        .filter((_, idx) => idx > 0)
        .map(msg => ({
          role: msg.role,
          content: msg.content
        }));

      // Call API
      const data = await chatWithPaper(paperId, query, provider, chatHistory);

      // Extract concepts from response if available
      const concepts = data.concepts || data.related_concepts || [];
      const papers = data.relevant_papers || [];

      // Append assistant message with sources and concepts
      setMessages(prev => [...prev, {
        role: 'assistant',
        content: data.response,
        sources: data.sources || [],
        concepts: concepts,
        papers: papers,
        confidence: data.confidence
      }]);
    } catch (err) {
      setMessages(prev => [...prev, {
        role: 'assistant',
        content: 'Failed to get a response from the research assistant. Please try again.',
        sources: [],
        concepts: []
      }]);
    } finally {
      setLoading(false);
      setReasoningStages([]);
    }
  };

  return (
    <div className="chat-container">
      {/* Messages area */}
      <div className="chat-messages">
        {messages.map((msg, idx) => (
          <div key={idx} className={`chat-message ${msg.role}`}>
            <div>{msg.content}</div>
            
            {/* Sources */}
            {msg.sources && msg.sources.length > 0 && (
              <div className="chat-sources" style={{ marginTop: '0.75rem' }}>
                <span style={{ fontSize: '0.7rem', color: 'var(--text-tertiary)', fontWeight: 600, textTransform: 'uppercase', letterSpacing: '0.04em' }}>Sources </span>
                {msg.sources.map((src, sIdx) => (
                  <span key={sIdx} className="chat-source-tag">
                    {src}
                  </span>
                ))}
              </div>
            )}

            {/* Related Concepts */}
            {msg.concepts && msg.concepts.length > 0 && (
              <div style={{ marginTop: '0.5rem', display: 'flex', flexWrap: 'wrap', gap: '0.35rem', alignItems: 'center' }}>
                <span style={{ fontSize: '0.7rem', color: 'var(--text-tertiary)', fontWeight: 600, textTransform: 'uppercase', letterSpacing: '0.04em', marginRight: '0.25rem' }}>Related Concepts </span>
                {msg.concepts.map((concept, cIdx) => (
                  <span key={cIdx} style={{
                    fontSize: '0.7rem',
                    padding: '2px 8px',
                    borderRadius: 'var(--radius-full)',
                    background: 'rgba(0, 117, 222, 0.08)',
                    color: 'var(--accent-blue)',
                    fontWeight: 600
                  }}>
                    {concept}
                  </span>
                ))}
              </div>
            )}

            {/* Relevant Papers */}
            {msg.papers && msg.papers.length > 0 && (
              <div style={{ marginTop: '0.5rem', display: 'flex', flexWrap: 'wrap', gap: '0.35rem', alignItems: 'center' }}>
                <span style={{ fontSize: '0.7rem', color: 'var(--text-tertiary)', fontWeight: 600, textTransform: 'uppercase', letterSpacing: '0.04em', marginRight: '0.25rem' }}>Papers </span>
                {msg.papers.map((paper, pIdx) => (
                  <span key={pIdx} style={{
                    fontSize: '0.7rem',
                    padding: '2px 8px',
                    borderRadius: 'var(--radius-full)',
                    background: 'rgba(26, 174, 57, 0.08)',
                    color: 'var(--accent-emerald)',
                    fontWeight: 600
                  }}>
                    {typeof paper === 'string' ? paper : paper.title || paper}
                  </span>
                ))}
              </div>
            )}

            {/* Confidence */}
            {msg.confidence && (
              <div style={{ marginTop: '0.5rem', fontSize: '0.7rem', color: 'var(--text-tertiary)' }}>
                Memory Confidence: {typeof msg.confidence === 'number' ? `${Math.round(msg.confidence * 100)}%` : msg.confidence}
              </div>
            )}
          </div>
        ))}

        {/* Reasoning progress indicator */}
        {loading && (
          <div className="chat-message assistant" style={{ display: 'flex', flexDirection: 'column', gap: '0.5rem', padding: '1rem' }}>
            {stages.map((stage, idx) => {
              const isComplete = reasoningStages.includes(stage.label);
              const isCurrent = !isComplete && reasoningStages.length === idx;
              return (
                <div key={idx} style={{ 
                  display: 'flex', 
                  alignItems: 'center', 
                  gap: '0.5rem',
                  fontSize: '0.8rem',
                  color: isComplete ? 'var(--accent-emerald)' : isCurrent ? 'var(--text-primary)' : 'var(--text-tertiary)',
                  transition: 'color 0.3s ease'
                }}>
                  {isComplete ? (
                    <span style={{ fontSize: '0.85rem' }}>✓</span>
                  ) : isCurrent ? (
                    <span className="spinner" style={{ width: '12px', height: '12px', borderWidth: '2px' }}></span>
                  ) : (
                    <span style={{ width: '12px', display: 'inline-block', textAlign: 'center', opacity: 0.3 }}>○</span>
                  )}
                  <span>{stage.label}</span>
                </div>
              );
            })}
          </div>
        )}

        <div ref={messagesEndRef} />
      </div>

      {/* Input area */}
      <form onSubmit={handleSubmit} className="chat-input-area">
        <input
          type="text"
          value={inputValue}
          onChange={(e) => setInputValue(e.target.value)}
          placeholder="Ask a question about the paper..."
          className="chat-input"
          disabled={loading}
        />
        <button
          type="submit"
          className="btn btn-primary"
          disabled={loading || !inputValue.trim()}
          style={{ borderRadius: 'var(--radius-lg)' }}
        >
          Send
        </button>
      </form>
    </div>
  );
}
