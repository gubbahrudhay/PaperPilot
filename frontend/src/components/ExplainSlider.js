'use client';

import { useState } from 'react';
import { EXPLAIN_LEVELS } from '@/lib/constants';

export default function ExplainSlider({ data = {}, paperId, provider, onTrigger }) {
  const [selectedLevel, setSelectedLevel] = useState(EXPLAIN_LEVELS[2].key); // Default to Undergrad

  const activeLevel = EXPLAIN_LEVELS.find(lvl => lvl.key === selectedLevel);
  const explanationData = data[selectedLevel];

  const handleGenerate = () => {
    onTrigger(selectedLevel);
  };

  return (
    <div style={{ display: 'flex', flexDirection: 'column', gap: '1.5rem' }}>
      
      {/* Header description */}
      <div className="card">
        <div className="section-header" style={{ marginBottom: 0 }}>
          <h3 className="section-title">Multi-Level Paper Explanation</h3>
          <p className="section-description">
            Adjust the slider or pick a complexity level below to re-explain the paper's contents. AI agents adapt terminology, density, and analogies to suit the selected audience.
          </p>
        </div>
      </div>

      {/* Slider selector */}
      <div className="card explain-slider-container">
        <div className="explain-levels">
          {EXPLAIN_LEVELS.map(lvl => (
            <button
              key={lvl.key}
              className={`explain-level-btn ${selectedLevel === lvl.key ? 'active' : ''}`}
              onClick={() => setSelectedLevel(lvl.key)}
            >
              <strong style={{ display: 'block', fontSize: '0.85rem' }}>{lvl.label}</strong>
              <span style={{ fontSize: '0.7rem', opacity: 0.8, display: 'block' }}>{lvl.description}</span>
            </button>
          ))}
        </div>

        {/* Selected level explanation display */}
        {explanationData ? (
          <div style={{ display: 'flex', flexDirection: 'column', gap: '1.5rem', animation: 'fadeIn 0.3s ease-out' }}>
            
            {/* The Main Explanation */}
            <div style={{ background: 'var(--bg-tertiary)', padding: '1.5rem', borderRadius: 'var(--radius-md)', border: '1px solid var(--border-subtle)' }}>
              <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem', marginBottom: '1rem' }}>
                <h4 style={{ fontSize: '1.1rem', fontWeight: 600 }}>
                  {activeLevel.label} Level Explanation
                </h4>
              </div>
              <p style={{
                fontSize: '0.95rem',
                lineHeight: '1.7',
                color: 'var(--text-primary)',
                whiteSpace: 'pre-wrap'
              }}>
                {explanationData.explanation}
              </p>
            </div>

            {/* Concepts and Analogies split */}
            <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(280px, 1fr))', gap: '1.5rem' }}>
              
              {/* Key Concepts */}
              {explanationData.key_concepts && explanationData.key_concepts.length > 0 && (
                <div className="card">
                  <h4 style={{ fontSize: '0.95rem', fontWeight: 600, marginBottom: '0.75rem', color: 'var(--accent-blue)', display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
                    Key Concepts Decoded
                  </h4>
                  <div className="tag-list" style={{ marginTop: '0.5rem' }}>
                    {explanationData.key_concepts.map((concept, idx) => (
                      <span key={idx} className="tag" style={{ borderLeft: '2px solid var(--accent-blue)', borderRadius: '4px', padding: '0.35rem 0.75rem', background: 'var(--bg-secondary)' }}>
                        {concept}
                      </span>
                    ))}
                  </div>
                </div>
              )}

              {/* Analogies */}
              {explanationData.analogies && explanationData.analogies.length > 0 && (
                <div className="card">
                  <h4 style={{ fontSize: '0.95rem', fontWeight: 600, marginBottom: '0.75rem', color: 'var(--accent-purple)', display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
                    Simple Analogies
                  </h4>
                  <ul className="bullet-list">
                    {explanationData.analogies.map((analogy, idx) => (
                      <li key={idx} style={{ color: 'var(--text-secondary)' }}>{analogy}</li>
                    ))}
                  </ul>
                </div>
              )}
            </div>

          </div>
        ) : (
          <div style={{ textAlign: 'center', padding: '3rem 0', display: 'flex', flexDirection: 'column', alignItems: 'center', gap: '1rem' }}>
            <h4 style={{ fontSize: '1.1rem', fontWeight: 600 }}>Explanation Not Yet Available</h4>
            <p style={{ color: 'var(--text-secondary)', maxWidth: '400px', fontSize: '0.85rem' }}>
              Generate a custom explanation tailored specifically to the {activeLevel.label} level.
            </p>
            <button className="btn btn-primary" onClick={handleGenerate} style={{ marginTop: '0.5rem' }}>
              Generate {activeLevel.label} Explanation
            </button>
          </div>
        )}
      </div>

    </div>
  );
}
