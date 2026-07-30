'use client';

export default function Pass3View({ data, loading, onTrigger }) {
  if (loading) {
    return (
      <div className="card">
        <div style={{ display: 'flex', flexDirection: 'column', gap: '1rem', alignItems: 'center', padding: '2rem 0' }}>
          <div className="spinner" style={{ width: '48px', height: '48px', borderWidth: '3px' }}></div>
          <h3 style={{ marginTop: '1rem' }}>Deep Dive Agent Analyzing Methodology...</h3>
          <p style={{ color: 'var(--text-secondary)', fontSize: '0.85rem' }}>This can take 30-45 seconds as the agent reconstructs the replication steps.</p>
        </div>
      </div>
    );
  }

  if (!data) {
    return (
      <div className="card" style={{ textAlign: 'center', padding: '3rem var(--space-xl)', display: 'flex', flexDirection: 'column', alignItems: 'center', gap: '1.25rem' }}>
        <h2 style={{ fontSize: '1.4rem', fontWeight: 700 }}>Perform Pass 3 — Deep Dive</h2>
        <p style={{ color: 'var(--text-secondary)', maxWidth: '550px', fontSize: '0.9rem', lineHeight: 1.6 }}>
          Analyze the paper's experimental setup and mathematical methodologies. The Deep Dive Agent reads the Methods and Discussion sections, extracts key assumptions, and generates a step-by-step replication guide.
        </p>
        <button className="btn btn-primary btn-lg" onClick={onTrigger} style={{ marginTop: '0.5rem' }}>
          Trigger Methodology Agent
        </button>
      </div>
    );
  }

  const {
    methodology_steps = [],
    assumptions = [],
    limitations_acknowledged = [],
    novel_techniques = [],
    replication_guide,
    future_work_suggested = [],
    technical_depth
  } = data;

  return (
    <div style={{ display: 'flex', flexDirection: 'column', gap: '1.5rem' }}>
      
      {/* Overview & Novelty */}
      <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(320px, 1fr))', gap: '1.5rem' }}>
        
        {/* Technical Depth assessment */}
        <div className="card" style={{ display: 'flex', flexDirection: 'column', gap: '0.75rem' }}>
          <h3 style={{ fontSize: '1.1rem', fontWeight: 600, display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
            Technical Depth &amp; Complexity
          </h3>
          <p style={{ fontSize: '0.95rem', color: 'var(--text-primary)', lineHeight: 1.6 }}>
            {technical_depth || 'No technical depth assessment available.'}
          </p>
        </div>

        {/* Novel Techniques */}
        {novel_techniques.length > 0 && (
          <div className="card" style={{ display: 'flex', flexDirection: 'column', gap: '0.75rem' }}>
            <h3 style={{ fontSize: '1.1rem', fontWeight: 600, display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
              Novel Techniques Introduced
            </h3>
            <div className="tag-list" style={{ marginTop: '0.25rem' }}>
              {novel_techniques.map((tech, idx) => (
                <span key={idx} className="tag" style={{ borderLeft: '2px solid var(--accent-blue)', borderRadius: '4px', padding: '0.35rem 0.75rem', background: 'var(--bg-secondary)' }}>
                  {tech}
                </span>
              ))}
            </div>
          </div>
        )}
      </div>

      {/* Methodology Timeline */}
      {methodology_steps.length > 0 && (
        <div className="card">
          <div className="section-header" style={{ marginBottom: '1.25rem' }}>
            <h3 className="section-title">Step-by-Step Methodology</h3>
            <p className="section-description">How the authors built their experiments, models, or theoretical proofs.</p>
          </div>

          <div className="method-steps">
            {methodology_steps.map((step) => (
              <div key={step.step_number} className="method-step">
                <div className="method-step-number">{step.step_number}</div>
                <div className="method-step-content">
                  <h4>{step.title}</h4>
                  <p style={{ marginBottom: step.details ? '0.5rem' : 0 }}>{step.description}</p>
                  {step.details && (
                    <p style={{ color: 'var(--text-tertiary)', fontSize: '0.8rem', fontStyle: 'italic' }}>
                      Details: {step.details}
                    </p>
                  )}
                </div>
              </div>
            ))}
          </div>
        </div>
      )}

      {/* Replication Guide */}
      {replication_guide && (
        <div className="card">
          <h3 style={{ fontSize: '1.1rem', fontWeight: 600, marginBottom: '0.75rem', display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
            Replication Guide
          </h3>
          <p style={{ fontSize: '0.85rem', color: 'var(--text-secondary)', marginBottom: '1rem' }}>
            Use this detailed checklist to reproduce the paper's experiments or implementation in your own lab.
          </p>
          <div style={{
            background: 'var(--bg-primary)',
            padding: '1.25rem',
            borderRadius: 'var(--radius-sm)',
            border: '1px solid var(--border-subtle)',
            fontFamily: 'var(--font-sans)',
            fontSize: '0.9rem',
            lineHeight: '1.6',
            color: 'var(--text-primary)',
            whiteSpace: 'pre-wrap'
          }}>
            {replication_guide}
          </div>
        </div>
      )}

      {/* Assumptions & Limitations & Future Work */}
      <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(280px, 1fr))', gap: '1.5rem' }}>
        
        {/* Assumptions */}
        {assumptions.length > 0 && (
          <div className="card">
            <h4 style={{ fontSize: '0.95rem', fontWeight: 600, marginBottom: '0.75rem', color: 'var(--accent-amber)' }}>
              Underlying Assumptions
            </h4>
            <ul className="bullet-list">
              {assumptions.map((item, idx) => (
                <li key={idx} style={{ color: 'var(--text-secondary)' }}>{item}</li>
              ))}
            </ul>
          </div>
        )}

        {/* Limitations */}
        {limitations_acknowledged.length > 0 && (
          <div className="card">
            <h4 style={{ fontSize: '0.95rem', fontWeight: 600, marginBottom: '0.75rem', color: 'var(--accent-rose)' }}>
              Acknowledged Limitations
            </h4>
            <ul className="bullet-list">
              {limitations_acknowledged.map((item, idx) => (
                <li key={idx} style={{ color: 'var(--text-secondary)' }}>{item}</li>
              ))}
            </ul>
          </div>
        )}

        {/* Future Work */}
        {future_work_suggested.length > 0 && (
          <div className="card">
            <h4 style={{ fontSize: '0.95rem', fontWeight: 600, marginBottom: '0.75rem', color: 'var(--accent-emerald)' }}>
              Future Work Directions
            </h4>
            <ul className="bullet-list">
              {future_work_suggested.map((item, idx) => (
                <li key={idx} style={{ color: 'var(--text-secondary)' }}>{item}</li>
              ))}
            </ul>
          </div>
        )}
      </div>

    </div>
  );
}
