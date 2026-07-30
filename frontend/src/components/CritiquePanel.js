'use client';

export default function CritiquePanel({ data, loading, onTrigger }) {
  if (loading) {
    return (
      <div className="card">
        <div style={{ display: 'flex', flexDirection: 'column', gap: '1rem', alignItems: 'center', padding: '2rem 0' }}>
          <div className="spinner" style={{ width: '48px', height: '48px', borderWidth: '3px' }}></div>
          <h3 style={{ marginTop: '1rem' }}>Critique Agent Reviewing Paper...</h3>
          <p style={{ color: 'var(--text-secondary)', fontSize: '0.85rem' }}>Simulating peer reviewer feedback on statistical rigor, validity, and reproducibility.</p>
        </div>
      </div>
    );
  }

  if (!data) {
    return (
      <div className="card" style={{ textAlign: 'center', padding: '3rem var(--space-xl)', display: 'flex', flexDirection: 'column', alignItems: 'center', gap: '1.25rem' }}>
        <h2 style={{ fontSize: '1.4rem', fontWeight: 700 }}>Simulate Peer Review &amp; Critique</h2>
        <p style={{ color: 'var(--text-secondary)', maxWidth: '550px', fontSize: '0.9rem', lineHeight: 1.6 }}>
          Run an automated peer review critique. The Critique Agent evaluates statistical significance, potential biases (selection, survival, etc.), methodological gaps, reproducibility, and assigns score metrics.
        </p>
        <button className="btn btn-primary btn-lg" onClick={onTrigger} style={{ marginTop: '0.5rem' }}>
          Run Peer Review Agent
        </button>
      </div>
    );
  }

  const {
    strengths = [],
    weaknesses = [],
    potential_biases = [],
    statistical_concerns = [],
    reproducibility_score = 5,
    trust_score = 5.0,
    overall_verdict,
    review_decision = 'Undecided'
  } = data;

  // Gauge details
  const radius = 45;
  const circumference = 2 * Math.PI * radius;
  const trustOffset = circumference - (trust_score / 10) * circumference;
  const reproOffset = circumference - (reproducibility_score / 10) * circumference;

  const getScoreColor = (score) => {
    if (score >= 7.5) return 'var(--accent-emerald)';
    if (score >= 5.0) return 'var(--accent-amber)';
    return 'var(--accent-rose)';
  };

  return (
    <div style={{ display: 'flex', flexDirection: 'column', gap: '1.5rem' }}>
      
      {/* Top metrics dashboard */}
      <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(280px, 1fr))', gap: '1.5rem' }}>
        
        {/* Trust score gauge */}
        <div className="card" style={{ display: 'flex', alignItems: 'center', gap: '1.5rem' }}>
          <div className="score-gauge" style={{ width: '100px', height: '100px' }}>
            <svg width="100" height="100" viewBox="0 0 100 100">
              <circle className="score-gauge-bg" cx="50" cy="50" r={radius} strokeWidth="6" />
              <circle
                className="score-gauge-fill"
                cx="50"
                cy="50"
                r={radius}
                strokeWidth="6"
                stroke={getScoreColor(trust_score)}
                strokeDasharray={circumference}
                strokeDashoffset={trustOffset}
              />
            </svg>
            <div className="score-gauge-value">
              <span className="score-gauge-number" style={{ fontSize: '1.4rem', color: getScoreColor(trust_score) }}>
                {trust_score.toFixed(1)}
              </span>
              <span className="score-gauge-label" style={{ fontSize: '0.6rem' }}>Trust</span>
            </div>
          </div>
          <div>
            <h4 style={{ fontSize: '0.95rem', fontWeight: 600, marginBottom: '0.25rem' }}>Trust Score</h4>
            <p style={{ fontSize: '0.8rem', color: 'var(--text-secondary)' }}>Overall quality, logical flow, and integrity of empirical findings.</p>
          </div>
        </div>

        {/* Reproducibility score gauge */}
        <div className="card" style={{ display: 'flex', alignItems: 'center', gap: '1.5rem' }}>
          <div className="score-gauge" style={{ width: '100px', height: '100px' }}>
            <svg width="100" height="100" viewBox="0 0 100 100">
              <circle className="score-gauge-bg" cx="50" cy="50" r={radius} strokeWidth="6" />
              <circle
                className="score-gauge-fill"
                cx="50"
                cy="50"
                r={radius}
                strokeWidth="6"
                stroke={getScoreColor(reproducibility_score)}
                strokeDasharray={circumference}
                strokeDashoffset={reproOffset}
              />
            </svg>
            <div className="score-gauge-value">
              <span className="score-gauge-number" style={{ fontSize: '1.4rem', color: getScoreColor(reproducibility_score) }}>
                {reproducibility_score}
              </span>
              <span className="score-gauge-label" style={{ fontSize: '0.6rem' }}>Repro</span>
            </div>
          </div>
          <div>
            <h4 style={{ fontSize: '0.95rem', fontWeight: 600, marginBottom: '0.25rem' }}>Reproducibility</h4>
            <p style={{ fontSize: '0.8rem', color: 'var(--text-secondary)' }}>Adequacy of method description, data transparency, and complexity of setup.</p>
          </div>
        </div>

        {/* Peer review decision */}
        <div className="card" style={{ display: 'flex', flexDirection: 'column', justifyContent: 'center', gap: '0.35rem' }}>
          <div>
            <span style={{ fontSize: '0.75rem', color: 'var(--text-secondary)', textTransform: 'uppercase', display: 'block' }}>Review Verdict</span>
            <span style={{
              fontSize: '1.2rem',
              fontWeight: 700,
              color: review_decision.toLowerCase().includes('accept') ? 'var(--accent-emerald)' : review_decision.toLowerCase().includes('reject') ? 'var(--accent-rose)' : 'var(--accent-amber)'
            }}>
              {review_decision}
            </span>
          </div>
          {overall_verdict && (
            <p style={{ fontSize: '0.8rem', color: 'var(--text-secondary)', lineHeight: 1.4 }}>
              {overall_verdict}
            </p>
          )}
        </div>
      </div>

      {/* Strengths & Weaknesses Column layout */}
      <div className="critique-grid">
        {/* Strengths */}
        <div className="critique-column card">
          <h3 style={{ borderBottom: '1px solid var(--border-subtle)', paddingBottom: '0.5rem', color: 'var(--accent-emerald)' }}>
            Strengths
          </h3>
          <div style={{ display: 'flex', flexDirection: 'column', gap: '0.5rem', marginTop: '0.75rem' }}>
            {strengths.map((str, idx) => (
              <div key={idx} className="critique-item strength">
                {str}
              </div>
            ))}
          </div>
        </div>

        {/* Weaknesses */}
        <div className="critique-column card">
          <h3 style={{ borderBottom: '1px solid var(--border-subtle)', paddingBottom: '0.5rem', color: 'var(--accent-rose)' }}>
            Weaknesses
          </h3>
          <div style={{ display: 'flex', flexDirection: 'column', gap: '0.5rem', marginTop: '0.75rem' }}>
            {weaknesses.map((weak, idx) => (
              <div key={idx} className="critique-item weakness">
                {weak}
              </div>
            ))}
          </div>
        </div>
      </div>

      {/* Biases assessment */}
      {potential_biases.length > 0 && (
        <div className="card">
          <h3 style={{ fontSize: '1.1rem', fontWeight: 600, marginBottom: '0.75rem', display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
            Bias &amp; Validity Assessments
          </h3>
          <div style={{ display: 'flex', flexDirection: 'column', gap: '1rem' }}>
            {potential_biases.map((bias, idx) => (
              <div key={idx} className="critique-item bias" style={{ margin: 0, padding: '1rem', background: 'var(--bg-tertiary)' }}>
                <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '0.5rem' }}>
                  <strong style={{ fontSize: '0.95rem', color: 'var(--text-primary)' }}>{bias.bias_type}</strong>
                  <span className={`bias-severity ${bias.severity}`}>
                    {bias.severity} risk
                  </span>
                </div>
                <p style={{ fontSize: '0.85rem', color: 'var(--text-secondary)', marginBottom: '0.5rem', lineHeight: '1.5' }}>
                  {bias.description}
                </p>
                {bias.mitigation && (
                  <div style={{ fontSize: '0.8rem', color: 'var(--text-tertiary)', background: 'var(--bg-secondary)', padding: '0.5rem', borderRadius: '4px' }}>
                    <span style={{ color: 'var(--accent-blue)', fontWeight: 600 }}>Mitigation: </span>
                    {bias.mitigation}
                  </div>
                )}
              </div>
            ))}
          </div>
        </div>
      )}

      {/* Statistical concerns */}
      {statistical_concerns.length > 0 && (
        <div className="card">
          <h3 style={{ fontSize: '1.1rem', fontWeight: 600, marginBottom: '0.75rem', display: 'flex', alignItems: 'center', gap: '0.5rem', color: 'var(--accent-amber)' }}>
            Statistical Rigor &amp; Concerns
          </h3>
          <ul className="bullet-list">
            {statistical_concerns.map((concern, idx) => (
              <li key={idx} style={{ color: 'var(--text-secondary)' }}>{concern}</li>
            ))}
          </ul>
        </div>
      )}

    </div>
  );
}
