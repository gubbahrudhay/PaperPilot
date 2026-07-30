'use client';

export default function Pass1View({ data, loading }) {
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
    return (
      <div className="card empty-state">
        <h3>Pass 1 Analysis Pending</h3>
        <p>The agent is currently parsing and skim-reading the paper. Please wait...</p>
      </div>
    );
  }

  const {
    problem,
    importance,
    main_contribution,
    key_findings = [],
    relevance_score = 50,
    recommended,
    recommendation_rationale,
    paper_type = 'Research'
  } = data;

  // Gauge calculations
  const radius = 50;
  const circumference = 2 * Math.PI * radius;
  const strokeDashoffset = circumference - (relevance_score / 100) * circumference;

  let gaugeColor = 'var(--accent-rose)';
  let scoreClass = 'low';
  if (relevance_score >= 70) {
    gaugeColor = 'var(--accent-emerald)';
    scoreClass = 'high';
  } else if (relevance_score >= 40) {
    gaugeColor = 'var(--accent-amber)';
    scoreClass = 'medium';
  }

  return (
    <div style={{ display: 'flex', flexDirection: 'column', gap: '1.5rem' }}>
      {/* Top metrics card */}
      <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(250px, 1fr))', gap: '1.5rem' }}>
        <div className="card" style={{ display: 'flex', alignItems: 'center', gap: '1.5rem' }}>
          <div className="score-gauge">
            <svg width="120" height="120">
              <circle className="score-gauge-bg" cx="60" cy="60" r={radius} />
              <circle
                className="score-gauge-fill"
                cx="60"
                cy="60"
                r={radius}
                stroke={gaugeColor}
                strokeDasharray={circumference}
                strokeDashoffset={strokeDashoffset}
              />
            </svg>
            <div className="score-gauge-value">
              <span className="score-gauge-number" style={{ color: gaugeColor }}>{relevance_score}</span>
              <span className="score-gauge-label">Relevance</span>
            </div>
          </div>
          <div>
            <h3 style={{ fontSize: '1.1rem', fontWeight: 600, marginBottom: '0.25rem' }}>Relevance Score</h3>
            <p style={{ fontSize: '0.85rem', color: 'var(--text-secondary)' }}>
              Assessed utility for academics in the field based on novelty and impact.
            </p>
          </div>
        </div>

        <div className="card" style={{ display: 'flex', flexDirection: 'column', justifyContent: 'center', gap: '0.5rem' }}>
          <div style={{ display: 'flex', alignItems: 'center', justifyItems: 'center', gap: '0.5rem' }}>
            <span className={`status-badge ${recommended ? 'complete' : 'error'}`}>
              {recommended ? 'Recommended' : 'Not Recommended'}
            </span>
            <span className="tag">{paper_type}</span>
          </div>
          <div>
            <h4 style={{ fontSize: '0.9rem', fontWeight: 600, marginTop: '0.5rem', marginBottom: '0.25rem' }}>Rationale</h4>
            <p style={{ fontSize: '0.85rem', color: 'var(--text-secondary)', lineHeight: '1.4' }}>
              {recommendation_rationale || 'No rationale provided.'}
            </p>
          </div>
        </div>
      </div>

      {/* Main findings card */}
      <div className="card" style={{ display: 'flex', flexDirection: 'column', gap: '1.5rem' }}>
        <div>
          <h3 style={{ fontSize: '1rem', fontWeight: 600, marginBottom: '0.5rem', display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
            Problem Addressed
          </h3>
          <p style={{ fontSize: '0.9rem', color: 'var(--text-secondary)', lineHeight: 1.6 }}>{problem}</p>
        </div>

        <hr style={{ border: 'none', borderTop: '1px solid var(--border-subtle)' }} />

        <div>
          <h3 style={{ fontSize: '1rem', fontWeight: 600, marginBottom: '0.5rem', display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
            Importance &amp; Impact
          </h3>
          <p style={{ fontSize: '0.9rem', color: 'var(--text-secondary)', lineHeight: 1.6 }}>{importance}</p>
        </div>

        <hr style={{ border: 'none', borderTop: '1px solid var(--border-subtle)' }} />

        <div>
          <h3 style={{ fontSize: '1rem', fontWeight: 600, marginBottom: '0.5rem', display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
            Main Contribution
          </h3>
          <p style={{ fontSize: '0.9rem', color: 'var(--text-secondary)', lineHeight: 1.6 }}>{main_contribution}</p>
        </div>

        <hr style={{ border: 'none', borderTop: '1px solid var(--border-subtle)' }} />

        <div>
          <h3 style={{ fontSize: '1rem', fontWeight: 600, marginBottom: '0.5rem', display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
            Key Findings
          </h3>
          <ul className="bullet-list" style={{ marginTop: '0.5rem' }}>
            {key_findings.map((finding, idx) => (
              <li key={idx}>{finding}</li>
            ))}
          </ul>
        </div>
      </div>
    </div>
  );
}
