'use client';

import { useState, useEffect } from 'react';
import Link from 'next/link';

export default function OnboardingWidget({ stats }) {
  const [dismissed, setDismissed] = useState(false);

  useEffect(() => {
    const isDismissed = localStorage.getItem('rl_onboarding_dismissed');
    if (isDismissed === 'true') {
      setDismissed(true);
    }
  }, []);

  const handleDismiss = () => {
    localStorage.setItem('rl_onboarding_dismissed', 'true');
    setDismissed(true);
  };

  if (dismissed) return null;

  const hasPaper = stats?.paper_memories > 0;
  const hasConcepts = (stats?.knowledge_nodes > 0) || (stats?.weak_concepts?.length > 0) || (stats?.strong_concepts?.length > 0);

  // Determine current step
  let currentStep = 1; // Setup is step 0 (already done)
  if (hasPaper) currentStep = 2;
  if (hasConcepts) currentStep = 3;

  const steps = [
    { id: 1, title: 'Upload your first paper', desc: 'Add a PDF to begin building your local knowledge graph.', done: hasPaper },
    { id: 2, title: 'Run Pass 1 (Overview)', desc: 'Open the paper and run the first analysis pass to extract core concepts.', done: hasConcepts },
    { id: 3, title: 'Ask a question', desc: 'Use the Chat feature to test your AI on the extracted knowledge.', done: false }, // We can't easily track this without backend changes, so we'll leave it as the final frontier
    { id: 4, title: 'View Knowledge Graph', desc: 'See how concepts connect across multiple papers in the Graph view.', done: false },
  ];

  const allDone = hasPaper && hasConcepts;

  return (
    <div style={{
      background: 'var(--bg-secondary)',
      border: '1px solid var(--accent-blue)',
      borderRadius: '16px',
      padding: '1.5rem',
      marginBottom: '1rem',
      position: 'relative',
      boxShadow: 'var(--shadow-sm)'
    }}>
      <button 
        onClick={handleDismiss}
        style={{
          position: 'absolute',
          top: '1rem',
          right: '1rem',
          background: 'none',
          border: 'none',
          color: 'var(--text-tertiary)',
          cursor: 'pointer',
          fontSize: '1.2rem',
          padding: '0.2rem'
        }}
        title="Dismiss onboarding"
      >
        ×
      </button>

      <h3 style={{ fontSize: '1.15rem', fontWeight: 600, color: 'var(--text-primary)', marginBottom: '0.5rem' }}>
        Welcome to Research Lens! 👋
      </h3>
      <p style={{ fontSize: '0.85rem', color: 'var(--text-secondary)', marginBottom: '1.5rem', maxWidth: '80%' }}>
        You're completely set up. Follow these steps to master your first paper and build your local AI research brain.
      </p>

      <div style={{ display: 'flex', flexDirection: 'column', gap: '1rem' }}>
        {steps.map((step, idx) => {
          const isActive = step.id === currentStep;
          const isDone = step.done;
          
          return (
            <div key={step.id} style={{
              display: 'flex',
              gap: '1rem',
              alignItems: 'flex-start',
              opacity: (isDone || isActive) ? 1 : 0.5
            }}>
              <div style={{
                width: '24px',
                height: '24px',
                borderRadius: '50%',
                background: isDone ? 'var(--accent-emerald)' : isActive ? 'var(--accent-blue)' : 'var(--bg-primary)',
                border: isActive ? 'none' : `1px solid ${isDone ? 'var(--accent-emerald)' : 'var(--border-subtle)'}`,
                color: isDone || isActive ? '#fff' : 'var(--text-tertiary)',
                display: 'flex',
                alignItems: 'center',
                justifyContent: 'center',
                fontSize: '0.75rem',
                fontWeight: 600,
                flexShrink: 0,
                marginTop: '0.1rem'
              }}>
                {isDone ? '✓' : step.id}
              </div>
              <div>
                <h4 style={{ 
                  fontSize: '0.9rem', 
                  fontWeight: isActive ? 600 : 500,
                  color: isDone ? 'var(--text-secondary)' : isActive ? 'var(--accent-blue)' : 'var(--text-tertiary)',
                  marginBottom: '0.2rem'
                }}>
                  {step.title}
                </h4>
                {(isActive || isDone) && (
                  <p style={{ fontSize: '0.8rem', color: 'var(--text-tertiary)', lineHeight: 1.4 }}>
                    {step.desc}
                  </p>
                )}
              </div>
            </div>
          );
        })}
      </div>

      {allDone && (
        <div style={{ marginTop: '1.5rem', paddingTop: '1rem', borderTop: '1px solid var(--border-subtle)' }}>
          <p style={{ fontSize: '0.85rem', color: 'var(--text-secondary)', marginBottom: '0.75rem' }}>
            You're off to a great start! Feel free to dismiss this guide and explore.
          </p>
          <button 
            onClick={handleDismiss}
            className="btn btn-primary"
            style={{ borderRadius: '8px', padding: '0.5rem 1rem', fontSize: '0.8rem' }}
          >
            Complete Onboarding
          </button>
        </div>
      )}
    </div>
  );
}
