'use client';

import { useState } from 'react';

function FigureImage({ paperId, figureId, caption }) {
  const [imgData, setImgData] = useState('');
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(false);

  useState(() => {
    let active = true;
    async function load() {
      try {
        const res = await fetch(`http://localhost:8000/api/papers/${paperId}/figures/${figureId}`);
        if (!res.ok) throw new Error();
        const data = await res.json();
        if (active && data.image_base64) {
          setImgData(`data:image/png;base64,${data.image_base64}`);
        }
      } catch (err) {
        if (active) setError(true);
      } finally {
        if (active) setLoading(false);
      }
    }
    load();
    return () => {
      active = false;
    };
  }, [paperId, figureId]);

  if (loading) {
    return (
      <div className="figure-image" style={{ display: 'flex', alignItems: 'center', justifyContent: 'center', background: 'var(--bg-secondary)', height: '180px' }}>
        <div className="spinner"></div>
      </div>
    );
  }

  if (error || !imgData) {
    return (
      <div className="figure-image" style={{ display: 'flex', alignItems: 'center', justifyContent: 'center', background: 'var(--bg-secondary)', height: '180px', color: 'var(--text-tertiary)' }}>
        Image Unavailable
      </div>
    );
  }

  return (
    <img
      src={imgData}
      alt={caption || 'Extracted paper figure'}
      className="figure-image"
    />
  );
}

export default function Pass2View({ data, figures = [], paperId, loading, isComplete, onTrigger }) {
  const [activeMediaTab, setActiveMediaTab] = useState('figures');

  if (loading) {
    return (
      <div className="card">
        <div style={{ display: 'flex', flexDirection: 'column', gap: '1rem' }}>
          <div className="loading-skeleton" style={{ height: '24px', width: '30%' }}></div>
          <div className="loading-skeleton" style={{ height: '80px', width: '100%' }}></div>
          <div className="loading-skeleton" style={{ height: '120px', width: '100%' }}></div>
        </div>
      </div>
    );
  }

  if (!data) {
    if (isComplete) {
      return (
        <div className="card empty-state">
          <h3>Pass 2 Analysis Failed</h3>
          <p>The agent encountered an error or failed to complete Pass 2 analysis.</p>
          <button className="btn btn-primary" onClick={onTrigger} style={{ marginTop: '1rem' }}>
            Retry Pass 2 Analysis
          </button>
        </div>
      );
    }
    return (
      <div className="card empty-state">
        <h3>Pass 2 Analysis Pending</h3>
        <p>The agent is currently performing results analysis, extracting metrics, and interpreting figures. Please wait...</p>
      </div>
    );
  }

  const {
    major_results = [],
    figure_analyses = [],
    table_analyses = [],
    best_model_or_approach,
    dataset_details,
    key_metrics = {},
    confidence_assessment,
    results_summary
  } = data;

  return (
    <div style={{ display: 'flex', flexDirection: 'column', gap: '1.5rem' }}>
      
      {/* Top Summary & Metadata */}
      <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(320px, 1fr))', gap: '1.5rem' }}>
        
        {/* Results Synthesis Panel */}
        <div className="card" style={{ display: 'flex', flexDirection: 'column', gap: '1rem' }}>
          <h3 style={{ fontSize: '1.1rem', fontWeight: 600, display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
            Results Synthesis
          </h3>
          <p style={{ fontSize: '0.9rem', color: 'var(--text-secondary)', lineHeight: 1.6 }}>
            {results_summary || 'No overall synthesis available.'}
          </p>
          {confidence_assessment && (
            <div style={{ marginTop: 'auto', padding: '0.75rem', background: 'var(--bg-secondary)', borderRadius: 'var(--radius-sm)', borderLeft: '3px solid var(--accent-cyan)' }}>
              <strong style={{ fontSize: '0.8rem', color: 'var(--accent-cyan)', display: 'block', textTransform: 'uppercase', marginBottom: '0.25rem' }}>Confidence Assessment</strong>
              <p style={{ fontSize: '0.85rem', color: 'var(--text-primary)' }}>{confidence_assessment}</p>
            </div>
          )}
        </div>

        {/* Key Metrics & Dataset */}
        <div className="card" style={{ display: 'flex', flexDirection: 'column', gap: '1rem' }}>
          <h3 style={{ fontSize: '1.1rem', fontWeight: 600, display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
            Core Methodology Metrics
          </h3>
          
          {best_model_or_approach && (
            <div>
              <span style={{ fontSize: '0.75rem', color: 'var(--text-secondary)', textTransform: 'uppercase', display: 'block' }}>Best Model / Approach</span>
              <span style={{ fontSize: '1rem', fontWeight: 600, color: 'var(--accent-blue)' }}>{best_model_or_approach}</span>
            </div>
          )}

          {dataset_details && (
            <div>
              <span style={{ fontSize: '0.75rem', color: 'var(--text-secondary)', textTransform: 'uppercase', display: 'block' }}>Dataset details</span>
              <p style={{ fontSize: '0.85rem', color: 'var(--text-primary)' }}>{dataset_details}</p>
            </div>
          )}

          {Object.keys(key_metrics).length > 0 && (
            <div>
              <span style={{ fontSize: '0.75rem', color: 'var(--text-secondary)', textTransform: 'uppercase', display: 'block', marginBottom: '0.5rem' }}>Key Performance Metrics</span>
              <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '0.5rem' }}>
                {Object.entries(key_metrics).map(([metricName, val]) => (
                  <div key={metricName} style={{ background: 'var(--bg-tertiary)', padding: '0.5rem', borderRadius: 'var(--radius-sm)', border: '1px solid var(--border-subtle)' }}>
                    <span style={{ fontSize: '0.75rem', color: 'var(--text-tertiary)', display: 'block', overflow: 'hidden', textOverflow: 'ellipsis', whiteSpace: 'nowrap' }} title={metricName}>
                      {metricName}
                    </span>
                    <strong style={{ fontSize: '0.9rem', color: 'var(--text-primary)' }}>{val}</strong>
                  </div>
                ))}
              </div>
            </div>
          )}
        </div>
      </div>

      {/* Major Findings Bullet Points */}
      {major_results.length > 0 && (
        <div className="card">
          <h3 style={{ fontSize: '1.1rem', fontWeight: 600, marginBottom: '0.75rem', display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
            Major Results &amp; Discoveries
          </h3>
          <ul className="bullet-list">
            {major_results.map((result, idx) => (
              <li key={idx}>{result}</li>
            ))}
          </ul>
        </div>
      )}

      {/* Visual Analytics Tabs (Figures & Tables) */}
      <div className="card" style={{ display: 'flex', flexDirection: 'column', gap: '1rem' }}>
        <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
          <h3 style={{ fontSize: '1.1rem', fontWeight: 600 }}>Visual Assets &amp; LLM Annotations</h3>
          
          <div className="tabs" style={{ background: 'var(--bg-primary)' }}>
            <button
              className={`tab ${activeMediaTab === 'figures' ? 'active' : ''}`}
              onClick={() => setActiveMediaTab('figures')}
            >
              Figures ({figures.length})
            </button>
            <button
              className={`tab ${activeMediaTab === 'tables' ? 'active' : ''}`}
              onClick={() => setActiveMediaTab('tables')}
            >
              Tables ({table_analyses.length})
            </button>
          </div>
        </div>

        {activeMediaTab === 'figures' ? (
          figures.length === 0 ? (
            <div className="empty-state">
              <p>No figures extracted from this document.</p>
            </div>
          ) : (
            <div className="figure-gallery">
              {figures.map((fig) => {
                const analysis = figure_analyses.find(a => a.figure_id === fig.figure_id);
                return (
                  <div key={fig.figure_id} className="figure-card">
                    <FigureImage paperId={paperId} figureId={fig.figure_id} caption={fig.caption} />
                    <div className="figure-info" style={{ display: 'flex', flexDirection: 'column', gap: '0.5rem' }}>
                      <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between' }}>
                        <span className="figure-label">Page {fig.page_number}</span>
                        {analysis?.importance && (
                          <span className={`bias-severity ${analysis.importance}`}>
                            {analysis.importance} importance
                          </span>
                        )}
                      </div>
                      <p className="figure-caption" style={{ fontWeight: 500, fontSize: '0.85rem' }}>
                        {fig.caption || `Figure ${fig.figure_id}`}
                      </p>
                      
                      {analysis && (
                        <div style={{ marginTop: '0.5rem', padding: '0.5rem', background: 'var(--bg-primary)', borderRadius: 'var(--radius-sm)', border: '1px solid var(--border-subtle)', fontSize: '0.8rem' }}>
                          <div style={{ marginBottom: '0.25rem' }}>
                            <strong style={{ color: 'var(--accent-blue)' }}>Insight: </strong>
                            <span style={{ color: 'var(--text-primary)' }}>{analysis.description}</span>
                          </div>
                          {analysis.key_trend && (
                            <div style={{ marginBottom: '0.25rem' }}>
                              <strong style={{ color: 'var(--accent-cyan)' }}>Trend: </strong>
                              <span style={{ color: 'var(--text-secondary)' }}>{analysis.key_trend}</span>
                            </div>
                          )}
                          {analysis.conclusion && (
                            <div>
                              <strong style={{ color: 'var(--accent-emerald)' }}>Takeaway: </strong>
                              <span style={{ color: 'var(--text-primary)' }}>{analysis.conclusion}</span>
                            </div>
                          )}
                        </div>
                      )}
                    </div>
                  </div>
                );
              })}
            </div>
          )
        ) : (
          table_analyses.length === 0 ? (
            <div className="empty-state">
              <p>No tables analyzed in this document.</p>
            </div>
          ) : (
            <div style={{ display: 'flex', flexDirection: 'column', gap: '1.5rem' }}>
              {table_analyses.map((table, idx) => (
                <div key={table.table_id || idx} style={{ background: 'var(--bg-tertiary)', padding: '1rem', borderRadius: 'var(--radius-md)', border: '1px solid var(--border-subtle)', display: 'flex', flexDirection: 'column', gap: '0.75rem' }}>
                  <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between' }}>
                    <span className="figure-label" style={{ color: 'var(--accent-purple)' }}>Table {table.table_id}</span>
                    {table.best_result && (
                      <span className="status-badge complete" style={{ textTransform: 'none' }}>
                        Best Result: {table.best_result}
                      </span>
                    )}
                  </div>
                  
                  <p style={{ fontSize: '0.9rem', fontWeight: 600, color: 'var(--text-primary)' }}>{table.description}</p>
                  
                  {table.notable_findings && (
                    <p style={{ fontSize: '0.85rem', color: 'var(--text-secondary)', borderLeft: '2px solid var(--accent-purple)', paddingLeft: '0.5rem' }}>
                      {table.notable_findings}
                    </p>
                  )}

                  {table.key_metrics && Object.keys(table.key_metrics).length > 0 && (
                    <div style={{ marginTop: '0.25rem' }}>
                      <strong style={{ fontSize: '0.75rem', color: 'var(--text-tertiary)', textTransform: 'uppercase' }}>Key Extracted Metrics</strong>
                      <div style={{ display: 'flex', gap: '0.5rem', flexWrap: 'wrap', marginTop: '0.25rem' }}>
                        {Object.entries(table.key_metrics).map(([k, v]) => (
                          <div key={k} style={{ background: 'var(--bg-secondary)', padding: '0.25rem 0.5rem', borderRadius: 'var(--radius-sm)', border: '1px solid var(--border-subtle)', fontSize: '0.75rem' }}>
                            <span style={{ color: 'var(--text-secondary)' }}>{k}: </span>
                            <strong style={{ color: 'var(--text-primary)' }}>{v}</strong>
                          </div>
                        ))}
                      </div>
                    </div>
                  )}
                </div>
              ))}
            </div>
          )
        )}
      </div>

    </div>
  );
}
