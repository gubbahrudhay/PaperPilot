'use client';

import { useState, useEffect } from 'react';
import { useRouter } from 'next/navigation';

const API_BASE = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8080/api/v1';

export default function SetupWizard() {
  const router = useRouter();
  const [step, setStep] = useState(1);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);

  // Form State
  const [health, setHealth] = useState(null);
  const [profileName, setProfileName] = useState('Local Researcher');
  const [interests, setInterests] = useState('AI, Machine Learning');
  const [models, setModels] = useState([]);
  const [defaultModel, setDefaultModel] = useState('');
  const [theme, setTheme] = useState('dark');

  // Step 1: Check System
  useEffect(() => {
    if (step === 2) {
      checkSystemHealth();
    }
  }, [step]);

  const checkSystemHealth = async () => {
    setLoading(true);
    setError(null);
    try {
      const res = await fetch(`${API_BASE}/health`);
      if (!res.ok) throw new Error('Failed to connect to backend');
      const data = await res.json();
      setHealth(data);
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  // Step 4: Detect Models
  useEffect(() => {
    if (step === 4) {
      fetchModels();
    }
  }, [step]);

  const fetchModels = async () => {
    setLoading(true);
    setError(null);
    try {
      const res = await fetch(`${API_BASE}/settings/ollama/models`);
      if (!res.ok) throw new Error('Failed to fetch Ollama models');
      const data = await res.json();
      if (data.status === 'connected') {
        setModels(data.models || []);
        if (data.models && data.models.length > 0) {
          setDefaultModel(data.models[0]);
        }
      } else {
        setError('Ollama is not connected. Make sure it is running.');
      }
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  const handleComplete = async () => {
    setLoading(true);
    try {
      const res = await fetch(`${API_BASE}/setup/complete`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          profile_name: profileName,
          research_interests: interests.split(',').map(s => s.trim()),
          default_model: defaultModel,
          theme
        })
      });
      if (!res.ok) throw new Error('Failed to save setup');
      router.push('/');
    } catch (err) {
      setError(err.message);
      setLoading(false);
    }
  };

  const renderStep = () => {
    switch (step) {
      case 1:
        return (
          <div className="setup-step">
            <h1>Welcome to Research Lens</h1>
            <p>Your local-first, AI-powered research environment.</p>
            <button className="primary-button" onClick={() => setStep(2)}>Begin Setup</button>
          </div>
        );
      case 2:
        return (
          <div className="setup-step">
            <h2>System Check</h2>
            {loading ? (
              <p>Checking services...</p>
            ) : error ? (
              <div className="error-box">
                <p><strong>Error:</strong> {error}</p>
                <button onClick={checkSystemHealth}>Retry</button>
              </div>
            ) : health ? (
              <div className="health-grid">
                <div className="health-item">
                  <span>Backend</span>
                  <span className={`status ${health.backend}`}>{health.backend}</span>
                </div>
                <div className="health-item">
                  <span>PostgreSQL</span>
                  <span className={`status ${health.postgres}`}>{health.postgres}</span>
                </div>
                <div className="health-item">
                  <span>Ollama</span>
                  <span className={`status ${health.ollama.status}`}>{health.ollama.status}</span>
                </div>
                <button className="primary-button" onClick={() => setStep(3)}>Continue</button>
              </div>
            ) : null}
          </div>
        );
      case 3:
        return (
          <div className="setup-step">
            <h2>Research Profile</h2>
            <div className="form-group">
              <label>Name</label>
              <input type="text" value={profileName} onChange={e => setProfileName(e.target.value)} />
            </div>
            <div className="form-group">
              <label>Research Interests (comma separated)</label>
              <input type="text" value={interests} onChange={e => setInterests(e.target.value)} />
            </div>
            <button className="primary-button" onClick={() => setStep(4)}>Continue</button>
          </div>
        );
      case 4:
        return (
          <div className="setup-step">
            <h2>AI Models</h2>
            {loading ? (
              <p>Detecting local Ollama models...</p>
            ) : error ? (
              <div className="error-box">
                <p><strong>Error:</strong> {error}</p>
                <button onClick={fetchModels}>Retry</button>
              </div>
            ) : models.length === 0 ? (
              <div className="error-box">
                <p>No models found. Please pull a model using <code>ollama pull llama3.2</code>.</p>
                <button onClick={fetchModels}>Refresh</button>
              </div>
            ) : (
              <div className="form-group">
                <label>Default Chat Model</label>
                <select value={defaultModel} onChange={e => setDefaultModel(e.target.value)}>
                  {models.map(m => (
                    <option key={m} value={m}>{m}</option>
                  ))}
                </select>
                <button className="primary-button" style={{marginTop: '1rem'}} onClick={() => setStep(5)}>Continue</button>
              </div>
            )}
          </div>
        );
      case 5:
        return (
          <div className="setup-step">
            <h2>Theme</h2>
            <div className="form-group">
              <select value={theme} onChange={e => setTheme(e.target.value)}>
                <option value="dark">Dark</option>
                <option value="light">Light</option>
                <option value="system">System</option>
              </select>
            </div>
            <button className="primary-button" onClick={() => setStep(6)}>Continue</button>
          </div>
        );
      case 6:
        return (
          <div className="setup-step">
            <h2>Complete</h2>
            <p>You're all set! Research Lens is ready to use.</p>
            <button className="primary-button" onClick={handleComplete} disabled={loading}>
              {loading ? 'Saving...' : 'Go to Dashboard'}
            </button>
            {error && <p className="error-text">{error}</p>}
          </div>
        );
    }
  };

  return (
    <div className="setup-wrapper" style={{
      display: 'flex',
      alignItems: 'center',
      justifyContent: 'center',
      minHeight: '100vh',
      padding: '2rem'
    }}>
      <div className="setup-card" style={{
        background: 'var(--bg-secondary)',
        padding: '2rem',
        borderRadius: '12px',
        width: '100%',
        maxWidth: '500px',
        border: '1px solid var(--border-subtle)',
        boxShadow: '0 10px 25px rgba(0,0,0,0.2)'
      }}>
        {renderStep()}
      </div>
    </div>
  );
}
