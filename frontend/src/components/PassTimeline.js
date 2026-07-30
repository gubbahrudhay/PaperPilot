'use client';

export default function PassTimeline({ pass1Done, pass2Done, pass3Done, currentAgent }) {
  const steps = [
    { key: 'pass1', label: 'Pass 1: Skim', done: pass1Done },
    { key: 'pass2', label: 'Pass 2: Core', done: pass2Done },
    { key: 'pass3', label: 'Pass 3: Deep Dive', done: pass3Done },
  ];

  return (
    <div className="pass-timeline card" style={{ marginBottom: '1.5rem', display: 'flex', flexDirection: 'column', gap: '0.75rem' }}>
      <div className="section-header" style={{ marginBottom: '0.5rem' }}>
        <h3 className="section-title">Reading Pipeline Progress</h3>
        <p className="section-description">The agent pipeline executes Pass 1 and Pass 2 automatically upon upload, and schedules Pass 3 on-demand.</p>
      </div>

      <div style={{ display: 'flex', alignItems: 'center', width: '100%', gap: '0.5rem' }}>
        {steps.map((step, index) => {
          let statusClass = 'pending';
          if (step.done) {
            statusClass = 'completed';
          } else if (currentAgent === step.key) {
            statusClass = 'active';
          }

          return (
            <div key={step.key} style={{ display: 'flex', alignItems: 'center', flex: index < steps.length - 1 ? 1 : 'none' }}>
              <div className="pass-step">
                <div className={`pass-dot ${statusClass}`}>
                  {step.done ? '✓' : index + 1}
                </div>
                <div className="pass-label">{step.label}</div>
              </div>
              {index < steps.length - 1 && (
                <div className={`pass-connector ${step.done && steps[index + 1].done ? 'completed' : ''}`} style={{ margin: '0 1rem' }}></div>
              )}
            </div>
          );
        })}
      </div>
    </div>
  );
}
