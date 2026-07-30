'use client';

import { useState, useEffect, useCallback } from 'react';
import Link from 'next/link';
import { listPapers, deletePaper, runGapAnalysis, getPaper } from '@/lib/api';
import { NoPapers } from '@/components/ErrorState';

export default function LibraryPage() {
  const [papers, setPapers] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  // Selection state for Gap Analysis
  const [selectedIds, setSelectedIds] = useState([]);
  const [gapLoading, setGapLoading] = useState(false);
  const [gapResult, setGapResult] = useState(null);
  const [provider, setProvider] = useState('gemini');

  const fetchPapers = useCallback(async () => {
    try {
      const data = await listPapers();
      setPapers(data.papers || []);
      setLoading(false);
    } catch (err) {
      setError(err.message);
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    fetchPapers();
  }, [fetchPapers]);

  const handleDelete = async (e, id) => {
    e.preventDefault();
    e.stopPropagation();
    if (!confirm('Are you sure you want to delete this paper?')) return;

    try {
      await deletePaper(id);
      setSelectedIds(prev => prev.filter(item => item !== id));
      fetchPapers();
    } catch (err) {
      alert('Delete failed: ' + err.message);
    }
  };

  const handleSelectToggle = (e, id) => {
    e.stopPropagation();
    setSelectedIds(prev =>
      prev.includes(id) ? prev.filter(item => item !== id) : [...prev, id]
    );
  };

  const handleRunGapAnalysis = async () => {
    if (selectedIds.length < 2) return;
    setGapLoading(true);
    setGapResult(null);

    try {
      // Trigger gap analysis on backend
      await runGapAnalysis(selectedIds, provider);
      
      // Poll one of the selected papers to find when gap output is set
      const targetId = selectedIds[0];
      const poll = setInterval(async () => {
        try {
          const detail = await getPaper(targetId);
          if (detail.gap) {
            clearInterval(poll);
            setGapResult(detail.gap);
            setGapLoading(false);
          } else if (detail.status === 'error') {
            clearInterval(poll);
            throw new Error(detail.error || 'Gap analysis failed.');
          }
        } catch (err) {
          clearInterval(poll);
          alert('Error during gap analysis: ' + err.message);
          setGapLoading(false);
        }
      }, 3000);

    } catch (err) {
      alert('Failed to start gap analysis: ' + err.message);
      setGapLoading(false);
    }
  };

  if (loading) {
    return (
      <div style={{ padding: '2rem 0' }}>
        <div className="section-header" style={{ marginBottom: '1.5rem' }}>
          <div className="loading-skeleton" style={{ height: '32px', width: '30%', marginBottom: '0.5rem' }}></div>
          <div className="loading-skeleton" style={{ height: '16px', width: '50%' }}></div>
        </div>
        <div className="library-grid">
          {[1, 2, 3].map((n) => (
            <div key={n} className="card" style={{ height: '220px' }}>
              <div className="loading-skeleton" style={{ height: '20px', width: '70%', marginBottom: '1rem' }}></div>
              <div className="loading-skeleton" style={{ height: '14px', width: '40%', marginBottom: '0.5rem' }}></div>
              <div className="loading-skeleton" style={{ height: '60px', width: '100%', marginBottom: '1rem' }}></div>
            </div>
          ))}
        </div>
      </div>
    );
  }

  return (
    <div style={{ paddingBottom: '6rem' }}>
      
      {/* Header */}
      <div className="section-header" style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start', flexWrap: 'wrap', gap: '1rem' }}>
        <div>
          <h1 className="section-title">Research Library</h1>
          <p className="section-description">
            Your repository of uploaded research papers. Monitor pipeline status and view full reports.
          </p>
        </div>
        <div style={{ display: 'flex', alignItems: 'center', gap: '0.75rem' }}>
          <label style={{ color: 'var(--text-secondary)', fontSize: '0.85rem' }}>Provider:</label>
          <select
            className="provider-select"
            value={provider}
            onChange={(e) => setProvider(e.target.value)}
          >
            <option value="gemini">Gemini</option>
            <option value="openai">OpenAI</option>
          </select>
        </div>
      </div>

      {error && (
        <div className="card" style={{ borderColor: 'var(--accent-rose)', margin: '1rem 0' }}>
          <p style={{ color: 'var(--accent-rose)' }}>{error}</p>
        </div>
      )}

      {papers.length === 0 ? (
        <NoPapers />
      ) : (
        <div className="library-grid" style={{ marginTop: '1.5rem' }}>
          {papers.map((paper) => {
            const isSelected = selectedIds.includes(paper.id);
            const authorText = paper.authors?.length > 0
              ? paper.authors.slice(0, 2).join(', ') + (paper.authors.length > 2 ? ' et al.' : '')
              : 'Unknown Authors';

            let scoreColor = 'var(--text-muted)';
            if (paper.relevance_score >= 70) scoreColor = 'var(--accent-emerald)';
            else if (paper.relevance_score >= 40) scoreColor = 'var(--accent-amber)';
            else if (paper.relevance_score > 0) scoreColor = 'var(--accent-rose)';

            return (
              <div
                key={paper.id}
                className={`paper-card ${isSelected ? 'selected' : ''}`}
                style={{
                  position: 'relative',
                  borderWidth: isSelected ? '2px' : '1px',
                  borderColor: isSelected ? 'var(--accent-blue)' : 'var(--border-subtle)',
                  paddingTop: '2.5rem'
                }}
              >
                {/* Selection Checkbox */}
                <div
                  onClick={(e) => handleSelectToggle(e, paper.id)}
                  style={{
                    position: 'absolute',
                    top: '1rem',
                    left: '1rem',
                    width: '20px',
                    height: '20px',
                    borderRadius: '4px',
                    border: '2px solid var(--border-medium)',
                    background: isSelected ? 'var(--accent-blue)' : 'transparent',
                    borderColor: isSelected ? 'var(--accent-blue)' : 'var(--border-medium)',
                    display: 'flex',
                    alignItems: 'center',
                    justifyContent: 'center',
                    cursor: 'pointer',
                    zIndex: 10
                  }}
                >
                  {isSelected && <span style={{ color: 'white', fontSize: '0.75rem', fontWeight: 'bold' }}>✓</span>}
                </div>

                {/* Delete Button */}
                <button
                  onClick={(e) => handleDelete(e, paper.id)}
                  style={{
                    position: 'absolute',
                    top: '0.75rem',
                    right: '0.75rem',
                    background: 'transparent',
                    border: 'none',
                    color: 'var(--text-tertiary)',
                    cursor: 'pointer',
                    fontSize: '0.85rem',
                    zIndex: 10,
                    padding: '4px',
                    transition: 'color 0.15s ease'
                  }}
                  onMouseEnter={(e) => e.target.style.color = 'var(--accent-rose)'}
                  onMouseLeave={(e) => e.target.style.color = 'var(--text-tertiary)'}
                  title="Delete paper"
                >
                  Delete
                </button>

                <Link href={`/paper/${paper.id}`} style={{ textDecoration: 'none', color: 'inherit' }}>
                  <h3 className="paper-card-title">{paper.title}</h3>
                  <div className="paper-card-authors">Authors: {authorText}</div>
                  <p className="paper-card-abstract">{paper.abstract_preview || 'No abstract preview available.'}</p>
                  
                  <div className="paper-card-footer">
                    {/* Pipeline statuses */}
                    <div className="paper-card-badges">
                      <span className={`agent-badge-text ${paper.has_pass1 ? 'completed' : ''}`} style={{ fontSize: '0.7rem', marginRight: '4px' }}>Skim</span>
                      <span className={`agent-badge-text ${paper.has_pass2 ? 'completed' : ''}`} style={{ fontSize: '0.7rem', marginRight: '4px' }}>Core</span>
                      <span className={`agent-badge-text ${paper.has_pass3 ? 'completed' : ''}`} style={{ fontSize: '0.7rem', marginRight: '4px' }}>Deep</span>
                      <span className={`agent-badge-text ${paper.has_critique ? 'completed' : ''}`} style={{ fontSize: '0.7rem', marginRight: '4px' }}>Critique</span>
                    </div>

                    {/* Relevance badge */}
                    {paper.relevance_score !== null && (
                      <span className="relevance-badge" style={{ background: scoreColor + '1a', color: scoreColor }}>
                        Score: {paper.relevance_score}
                      </span>
                    )}

                    {/* General status badge */}
                    {paper.status === 'processing' && (
                      <span className="status-badge processing">
                        Skimming...
                      </span>
                    )}
                  </div>
                </Link>
              </div>
            );
          })}
        </div>
      )}

      {/* Floating Action Drawer for Gap Analysis */}
      {selectedIds.length > 0 && (
        <div style={{
          position: 'fixed',
          bottom: '1.5rem',
          left: '50%',
          transform: 'translateX(-50%)',
          background: 'var(--bg-glass)',
          backdropFilter: 'blur(20px) saturate(1.5)',
          border: '1px solid var(--border-medium)',
          borderRadius: 'var(--radius-xl)',
          padding: '1rem 2rem',
          display: 'flex',
          alignItems: 'center',
          gap: '1.5rem',
          boxShadow: 'var(--shadow-lg)',
          zIndex: 100,
          animation: 'slideUp 0.3s cubic-bezier(0.34, 1.56, 0.64, 1) both'
        }}>
          <span style={{ fontSize: '0.9rem', fontWeight: 500 }}>
            <strong>{selectedIds.length}</strong> papers selected
          </span>
          {selectedIds.length >= 2 ? (
            <button className="btn btn-primary" onClick={handleRunGapAnalysis}>
              Analyze Research Gaps
            </button>
          ) : (
            <span style={{ fontSize: '0.8rem', color: 'var(--text-secondary)' }}>
              Select 2 or more papers to compare literature gaps
            </span>
          )}
          <button
            className="btn btn-ghost btn-sm"
            onClick={() => setSelectedIds([])}
            style={{ padding: '2px 8px' }}
          >
            Clear
          </button>
        </div>
      )}

      {/* Gap Analysis overlay modal */}
      {(gapLoading || gapResult) && (
        <div style={{
          position: 'fixed',
          inset: 0,
          background: 'rgba(0, 0, 0, 0.5)',
          display: 'flex',
          alignItems: 'center',
          justifyContent: 'center',
          zIndex: 1000,
          padding: '2rem',
          backdropFilter: 'blur(8px)'
        }}>
          <div className="card" style={{
            width: '100%',
            maxWidth: '800px',
            maxHeight: '85vh',
            overflowY: 'auto',
            background: 'var(--bg-secondary)',
            display: 'flex',
            flexDirection: 'column',
            gap: '1.5rem',
            animation: 'fadeIn 0.3s ease-out'
          }}>
            
            {gapLoading ? (
              <div style={{ textAlign: 'center', padding: '4rem 0', display: 'flex', flexDirection: 'column', alignItems: 'center', gap: '1.25rem' }}>
                <div className="spinner" style={{ width: '48px', height: '48px', borderWidth: '3px' }}></div>
                <h3 style={{ fontSize: '1.2rem', fontWeight: 700 }}>Synthesizing Cross-Paper Literature Gaps...</h3>
                <p style={{ color: 'var(--text-secondary)', fontSize: '0.85rem', maxWidth: '400px' }}>
                  The Research Gap Agent is comparing abstracts, identifying contradictions, and highlighting unaddressed opportunities.
                </p>
              </div>
            ) : (
              <>
                <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', borderBottom: '1px solid var(--border-subtle)', paddingBottom: '0.75rem' }}>
                  <h2 style={{ fontSize: '1.3rem', fontWeight: 700, display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
                    Literature Gap Analysis Report
                  </h2>
                  <button
                    className="btn btn-ghost btn-sm"
                    onClick={() => setGapResult(null)}
                    style={{ fontSize: '1.2rem', padding: '0.25rem 0.5rem' }}
                  >
                    Close
                  </button>
                </div>

                {/* Synthesis */}
                {gapResult.synthesis && (
                  <div>
                    <h4 style={{ fontSize: '0.95rem', fontWeight: 600, color: 'var(--accent-blue)', marginBottom: '0.5rem' }}>Literature Synthesis</h4>
                    <p style={{ fontSize: '0.9rem', color: 'var(--text-primary)', lineHeight: 1.6 }}>{gapResult.synthesis}</p>
                  </div>
                )}

                {/* Common Themes & Emerging Trends */}
                <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(280px, 1fr))', gap: '1.5rem' }}>
                  {gapResult.common_themes?.length > 0 && (
                    <div>
                      <h4 style={{ fontSize: '0.95rem', fontWeight: 600, color: 'var(--accent-emerald)', marginBottom: '0.5rem' }}>Common Themes</h4>
                      <ul className="bullet-list">
                        {gapResult.common_themes.map((theme, idx) => (
                          <li key={idx} style={{ fontSize: '0.85rem' }}>{theme}</li>
                        ))}
                      </ul>
                    </div>
                  )}

                  {gapResult.emerging_trends?.length > 0 && (
                    <div>
                      <h4 style={{ fontSize: '0.95rem', fontWeight: 600, color: 'var(--accent-cyan)', marginBottom: '0.5rem' }}>Emerging Trends</h4>
                      <ul className="bullet-list">
                        {gapResult.emerging_trends.map((trend, idx) => (
                          <li key={idx} style={{ fontSize: '0.85rem' }}>{trend}</li>
                        ))}
                      </ul>
                    </div>
                  )}
                </div>

                {/* Contradictions */}
                {gapResult.contradictions?.length > 0 && (
                  <div>
                    <h4 style={{ fontSize: '0.95rem', fontWeight: 600, color: 'var(--accent-rose)', marginBottom: '0.5rem' }}>Literature Contradictions</h4>
                    <div style={{ display: 'flex', flexDirection: 'column', gap: '0.75rem' }}>
                      {gapResult.contradictions.map((contra, idx) => (
                        <div key={idx} style={{ background: 'var(--bg-tertiary)', padding: '0.75rem', borderRadius: 'var(--radius-sm)', borderLeft: '3px solid var(--accent-rose)' }}>
                          <div style={{ display: 'flex', justifyContent: 'space-between', fontSize: '0.75rem', color: 'var(--text-secondary)', marginBottom: '0.25rem' }}>
                            <span>Topic: <strong>{contra.topic}</strong></span>
                            <span>{contra.paper_a} vs {contra.paper_b}</span>
                          </div>
                          <p style={{ fontSize: '0.85rem', color: 'var(--text-primary)', lineHeight: 1.4 }}>{contra.description}</p>
                        </div>
                      ))}
                    </div>
                  </div>
                )}

                {/* Opportunities & Unanswered Questions */}
                <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(280px, 1fr))', gap: '1.5rem' }}>
                  {gapResult.research_opportunities?.length > 0 && (
                    <div>
                      <h4 style={{ fontSize: '0.95rem', fontWeight: 600, color: 'var(--accent-purple)', marginBottom: '0.5rem' }}>Research Opportunities</h4>
                      <ul className="bullet-list">
                        {gapResult.research_opportunities.map((opp, idx) => (
                          <li key={idx} style={{ fontSize: '0.85rem' }}>{opp}</li>
                        ))}
                      </ul>
                    </div>
                  )}

                  {gapResult.unanswered_questions?.length > 0 && (
                    <div>
                      <h4 style={{ fontSize: '0.95rem', fontWeight: 600, color: 'var(--accent-amber)', marginBottom: '0.5rem' }}>Unanswered Questions</h4>
                      <ul className="bullet-list">
                        {gapResult.unanswered_questions.map((q, idx) => (
                          <li key={idx} style={{ fontSize: '0.85rem' }}>{q}</li>
                        ))}
                      </ul>
                    </div>
                  )}
                </div>

                <div style={{ borderTop: '1px solid var(--border-subtle)', paddingTop: '0.75rem', display: 'flex', justifyContent: 'flex-end' }}>
                  <button className="btn btn-secondary" onClick={() => setGapResult(null)}>
                    Close Report
                  </button>
                </div>
              </>
            )}

          </div>
        </div>
      )}

    </div>
  );
}
