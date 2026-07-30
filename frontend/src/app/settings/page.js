'use client';

import { useState, useEffect } from 'react';

const API = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000/api/v1';

export default function SettingsPage() {
  const [activeTab, setActiveTab] = useState('general');
  
  // General
  const [profile, setProfile] = useState({ name: '', research_interests: [] });
  const [settings, setSettings] = useState({});
  
  // AI Models
  const [models, setModels] = useState([]);
  const [ollamaStatus, setOllamaStatus] = useState('checking');
  const [defaultModel, setDefaultModel] = useState('');
  
  // Storage
  const [storage, setStorage] = useState(null);
  
  // Backup
  const [backups, setBackups] = useState([]);
  const [backupLoading, setBackupLoading] = useState(false);
  
  // System
  const [health, setHealth] = useState(null);
  
  const [saving, setSaving] = useState(false);
  const [saveMessage, setSaveMessage] = useState('');

  useEffect(() => {
    loadSettings();
    loadHealth();
  }, []);

  useEffect(() => {
    if (activeTab === 'models') loadModels();
    if (activeTab === 'storage') loadStorage();
    if (activeTab === 'backup') loadBackups();
    if (activeTab === 'system') loadHealth();
  }, [activeTab]);

  const loadSettings = async () => {
    try {
      const res = await fetch(`${API}/settings`);
      if (res.ok) {
        const data = await res.json();
        setSettings(data);
        setDefaultModel(data.default_model || '');
        setProfile({
          name: data.profile_name || 'Local Researcher',
          research_interests: data.research_interests || []
        });
      }
    } catch (err) {
      console.error('Failed to load settings:', err);
    }
  };

  const loadModels = async () => {
    setOllamaStatus('checking');
    try {
      const res = await fetch(`${API}/settings/ollama/models`);
      if (res.ok) {
        const data = await res.json();
        if (data.status === 'connected') {
          setModels(data.models || []);
          setOllamaStatus('connected');
        } else {
          setOllamaStatus('offline');
        }
      } else {
        setOllamaStatus('offline');
      }
    } catch {
      setOllamaStatus('offline');
    }
  };

  const loadStorage = async () => {
    try {
      const res = await fetch(`${API}/storage`);
      if (res.ok) setStorage(await res.json());
    } catch (err) {
      console.error('Failed to load storage stats:', err);
    }
  };

  const loadBackups = async () => {
    try {
      const res = await fetch(`${API}/backup/list`);
      if (res.ok) {
        const data = await res.json();
        setBackups(data.backups || []);
      }
    } catch (err) {
      console.error('Failed to load backups:', err);
    }
  };

  const loadHealth = async () => {
    try {
      const res = await fetch(`${API}/health`);
      if (res.ok) setHealth(await res.json());
    } catch (err) {
      console.error('Failed to load health:', err);
    }
  };

  const handleSaveSettings = async () => {
    setSaving(true);
    try {
      const res = await fetch(`${API}/setup/complete`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          profile_name: profile.name,
          research_interests: profile.research_interests,
          default_model: defaultModel,
          theme: settings.theme || 'dark'
        })
      });
      if (res.ok) {
        setSaveMessage('Settings saved successfully.');
      } else {
        setSaveMessage('Failed to save settings.');
      }
    } catch {
      setSaveMessage('Error saving settings.');
    } finally {
      setSaving(false);
      setTimeout(() => setSaveMessage(''), 3000);
    }
  };

  const handleCreateBackup = async () => {
    setBackupLoading(true);
    try {
      const res = await fetch(`${API}/backup/export`, { method: 'POST' });
      if (res.ok) {
        setSaveMessage('Backup created successfully.');
        loadBackups();
      }
    } catch {
      setSaveMessage('Backup failed.');
    } finally {
      setBackupLoading(false);
      setTimeout(() => setSaveMessage(''), 3000);
    }
  };

  const tabs = [
    { id: 'general', label: 'General' },
    { id: 'models', label: 'AI Models' },
    { id: 'storage', label: 'Storage' },
    { id: 'backup', label: 'Backup' },
    { id: 'system', label: 'System' },
  ];

  const statusColor = (status) => {
    if (status === 'connected' || status === 'healthy' || status === true) return 'var(--accent-emerald)';
    if (status === 'checking') return 'var(--accent-amber)';
    return 'var(--accent-rose)';
  };

  const statusDot = (status) => (
    <span style={{
      display: 'inline-block',
      width: '8px',
      height: '8px',
      borderRadius: '50%',
      background: statusColor(status),
      marginRight: '0.5rem'
    }} />
  );

  return (
    <div style={{ display: 'flex', flexDirection: 'column', gap: '2rem', paddingBottom: '4rem' }}>
      <h1 style={{ fontSize: '2rem', fontWeight: 700, color: 'var(--text-primary)', letterSpacing: '-0.5px' }}>
        Settings
      </h1>

      {saveMessage && (
        <div style={{
          padding: '0.75rem 1rem',
          borderRadius: '8px',
          background: 'rgba(26, 174, 57, 0.08)',
          border: '1px solid var(--accent-emerald)',
          color: 'var(--accent-emerald)',
          fontSize: '0.85rem',
          fontWeight: 500
        }}>
          {saveMessage}
        </div>
      )}

      {/* Tab Navigation */}
      <div style={{ 
        display: 'flex', 
        gap: '0.25rem', 
        borderBottom: '1px solid var(--border-subtle)',
        paddingBottom: '0'
      }}>
        {tabs.map(tab => (
          <button
            key={tab.id}
            onClick={() => setActiveTab(tab.id)}
            style={{
              padding: '0.6rem 1.25rem',
              fontSize: '0.85rem',
              fontWeight: activeTab === tab.id ? 600 : 500,
              color: activeTab === tab.id ? 'var(--text-primary)' : 'var(--text-tertiary)',
              background: 'transparent',
              border: 'none',
              borderBottom: activeTab === tab.id ? '2px solid var(--text-primary)' : '2px solid transparent',
              cursor: 'pointer',
              transition: 'all 0.15s ease',
              marginBottom: '-1px'
            }}
          >
            {tab.label}
          </button>
        ))}
      </div>

      {/* Tab Content */}
      <div style={{ minHeight: '400px' }}>

        {/* ---- GENERAL ---- */}
        {activeTab === 'general' && (
          <div style={{ display: 'flex', flexDirection: 'column', gap: '1.5rem', maxWidth: '600px' }}>
            <div className="form-group">
              <label style={labelStyle}>Profile Name</label>
              <input
                type="text"
                value={profile.name}
                onChange={e => setProfile({ ...profile, name: e.target.value })}
                style={inputStyle}
              />
            </div>
            <div className="form-group">
              <label style={labelStyle}>Research Interests</label>
              <input
                type="text"
                value={profile.research_interests.join(', ')}
                onChange={e => setProfile({ ...profile, research_interests: e.target.value.split(',').map(s => s.trim()) })}
                style={inputStyle}
                placeholder="AI, Machine Learning, NLP"
              />
            </div>
            <div className="form-group">
              <label style={labelStyle}>Theme</label>
              <select
                value={settings.theme || 'dark'}
                onChange={e => setSettings({ ...settings, theme: e.target.value })}
                style={inputStyle}
              >
                <option value="dark">Dark</option>
                <option value="light">Light</option>
                <option value="system">System</option>
              </select>
            </div>

            <div style={{ borderTop: '1px solid var(--border-subtle)', paddingTop: '1.5rem', marginTop: '0.5rem' }}>
              <button className="btn btn-primary" onClick={handleSaveSettings} disabled={saving} style={{ borderRadius: '8px', padding: '0.6rem 1.5rem', fontSize: '0.85rem' }}>
                {saving ? 'Saving...' : 'Save Settings'}
              </button>
            </div>

            <div style={{ borderTop: '1px solid var(--border-subtle)', paddingTop: '1.5rem', display: 'flex', flexDirection: 'column', gap: '0.75rem' }}>
              <h4 style={{ fontSize: '0.85rem', fontWeight: 600, color: 'var(--text-secondary)', textTransform: 'uppercase', letterSpacing: '0.04em' }}>Actions</h4>
              <div style={{ display: 'flex', gap: '0.75rem', flexWrap: 'wrap' }}>
                <button className="btn btn-secondary" onClick={() => window.location.href = '/setup'} style={actionBtnStyle}>Run Setup Again</button>
                <button className="btn btn-secondary" onClick={() => { if(confirm('Reset all settings to defaults?')) { /* reset logic */ } }} style={actionBtnStyle}>Reset Settings</button>
              </div>
            </div>
          </div>
        )}

        {/* ---- AI MODELS ---- */}
        {activeTab === 'models' && (
          <div style={{ display: 'flex', flexDirection: 'column', gap: '1.5rem', maxWidth: '600px' }}>
            <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
              {statusDot(ollamaStatus)}
              <span style={{ fontSize: '0.9rem', fontWeight: 600, color: 'var(--text-primary)' }}>
                Ollama — {ollamaStatus === 'connected' ? 'Connected' : ollamaStatus === 'checking' ? 'Checking...' : 'Offline'}
              </span>
            </div>

            {ollamaStatus === 'offline' && (
              <div style={{
                padding: '1rem',
                borderRadius: '8px',
                background: 'rgba(221, 91, 0, 0.06)',
                border: '1px solid var(--accent-amber)',
                fontSize: '0.85rem',
                color: 'var(--text-secondary)'
              }}>
                <strong>Ollama isn't running.</strong><br />
                Start Ollama and refresh this page.<br />
                <code style={{ fontSize: '0.8rem', color: 'var(--text-tertiary)' }}>Current URL: http://localhost:11434</code>
              </div>
            )}

            {ollamaStatus === 'connected' && models.length === 0 && (
              <div style={{
                padding: '1rem',
                borderRadius: '8px',
                background: 'rgba(221, 91, 0, 0.06)',
                border: '1px solid var(--accent-amber)',
                fontSize: '0.85rem',
                color: 'var(--text-secondary)'
              }}>
                <strong>No Ollama models found.</strong><br />
                Run <code>ollama pull llama3.2</code> to download a model.
              </div>
            )}

            {models.length > 0 && (
              <>
                <div className="form-group">
                  <label style={labelStyle}>Default Chat Model</label>
                  <select value={defaultModel} onChange={e => setDefaultModel(e.target.value)} style={inputStyle}>
                    {models.map(m => <option key={m} value={m}>{m}</option>)}
                  </select>
                </div>
                <div style={{ fontSize: '0.8rem', color: 'var(--text-tertiary)' }}>
                  {models.length} model{models.length !== 1 ? 's' : ''} installed
                </div>
                <button className="btn btn-primary" onClick={handleSaveSettings} disabled={saving} style={{ borderRadius: '8px', padding: '0.6rem 1.5rem', fontSize: '0.85rem', alignSelf: 'flex-start' }}>
                  {saving ? 'Saving...' : 'Save Model Selection'}
                </button>
              </>
            )}

            <button className="btn btn-secondary" onClick={loadModels} style={actionBtnStyle}>
              Refresh Models
            </button>
          </div>
        )}

        {/* ---- STORAGE ---- */}
        {activeTab === 'storage' && (
          <div style={{ display: 'flex', flexDirection: 'column', gap: '1rem', maxWidth: '500px' }}>
            {!storage ? (
              <p style={{ color: 'var(--text-tertiary)', fontSize: '0.85rem' }}>Loading storage stats...</p>
            ) : (
              <>
                {[
                  { label: 'Uploads', value: storage.uploads },
                  { label: 'PostgreSQL', value: storage.postgres },
                  { label: 'ChromaDB', value: storage.chroma },
                  { label: 'Cognee Memory', value: storage.cognee },
                  { label: 'Logs', value: storage.logs },
                  { label: 'Backups', value: storage.backups },
                ].map(item => (
                  <div key={item.label} style={{
                    display: 'flex',
                    justifyContent: 'space-between',
                    padding: '0.75rem 0',
                    borderBottom: '1px solid var(--border-subtle)',
                    fontSize: '0.85rem'
                  }}>
                    <span style={{ color: 'var(--text-secondary)' }}>{item.label}</span>
                    <span style={{ fontWeight: 600, color: 'var(--text-primary)' }}>{item.value}</span>
                  </div>
                ))}
                <div style={{
                  display: 'flex',
                  justifyContent: 'space-between',
                  padding: '0.75rem 0',
                  fontSize: '0.95rem',
                  fontWeight: 700
                }}>
                  <span style={{ color: 'var(--text-primary)' }}>Total</span>
                  <span style={{ color: 'var(--text-primary)' }}>{storage.total}</span>
                </div>
                <button className="btn btn-secondary" onClick={loadStorage} style={actionBtnStyle}>
                  Refresh
                </button>
              </>
            )}
          </div>
        )}

        {/* ---- BACKUP ---- */}
        {activeTab === 'backup' && (
          <div style={{ display: 'flex', flexDirection: 'column', gap: '1.5rem', maxWidth: '600px' }}>
            <div style={{ display: 'flex', gap: '0.75rem' }}>
              <button className="btn btn-primary" onClick={handleCreateBackup} disabled={backupLoading} style={{ borderRadius: '8px', padding: '0.6rem 1.5rem', fontSize: '0.85rem' }}>
                {backupLoading ? 'Creating...' : 'Create Backup'}
              </button>
              <button className="btn btn-secondary" onClick={loadBackups} style={actionBtnStyle}>
                Refresh
              </button>
            </div>

            {backups.length === 0 ? (
              <p style={{ color: 'var(--text-tertiary)', fontSize: '0.85rem' }}>
                No backups yet. Create your first backup to protect your research data.
              </p>
            ) : (
              <div style={{ display: 'flex', flexDirection: 'column', gap: '0.5rem' }}>
                {backups.map((backup, idx) => (
                  <div key={idx} style={{
                    display: 'flex',
                    justifyContent: 'space-between',
                    alignItems: 'center',
                    padding: '0.75rem 1rem',
                    borderRadius: '8px',
                    border: '1px solid var(--border-subtle)',
                    background: 'var(--bg-secondary)',
                    fontSize: '0.85rem'
                  }}>
                    <div>
                      <div style={{ fontWeight: 600, color: 'var(--text-primary)' }}>{backup.name || backup.filename}</div>
                      <div style={{ fontSize: '0.75rem', color: 'var(--text-tertiary)', marginTop: '2px' }}>
                        {backup.created || backup.date || 'Unknown date'} {backup.size ? `· ${backup.size}` : ''}
                      </div>
                    </div>
                  </div>
                ))}
              </div>
            )}
          </div>
        )}

        {/* ---- SYSTEM ---- */}
        {activeTab === 'system' && (
          <div style={{ display: 'flex', flexDirection: 'column', gap: '1rem', maxWidth: '500px' }}>
            {!health ? (
              <p style={{ color: 'var(--text-tertiary)', fontSize: '0.85rem' }}>Loading system status...</p>
            ) : (
              <>
                {[
                  { label: 'Backend', status: health.backend || 'healthy' },
                  { label: 'PostgreSQL', status: health.postgres || 'unknown' },
                  { label: 'ChromaDB', status: health.chroma || health.chromadb || 'unknown' },
                  { label: 'Cognee', status: health.cognee || 'unknown' },
                  { label: 'Ollama', status: health.ollama?.status || 'unknown' },
                ].map(item => (
                  <div key={item.label} style={{
                    display: 'flex',
                    justifyContent: 'space-between',
                    alignItems: 'center',
                    padding: '0.75rem 0',
                    borderBottom: '1px solid var(--border-subtle)',
                    fontSize: '0.85rem'
                  }}>
                    <span style={{ color: 'var(--text-secondary)' }}>{item.label}</span>
                    <span style={{ display: 'flex', alignItems: 'center' }}>
                      {statusDot(item.status)}
                      <span style={{ fontWeight: 600, color: statusColor(item.status), textTransform: 'capitalize' }}>
                        {String(item.status)}
                      </span>
                    </span>
                  </div>
                ))}

                {health.ollama?.model_count !== undefined && (
                  <div style={{ fontSize: '0.8rem', color: 'var(--text-tertiary)', marginTop: '0.5rem' }}>
                    Ollama Models: {health.ollama.model_count}
                  </div>
                )}

                {health.version && (
                  <div style={{ fontSize: '0.8rem', color: 'var(--text-tertiary)' }}>
                    Backend Version: {health.version}
                  </div>
                )}

                <button className="btn btn-secondary" onClick={loadHealth} style={{ ...actionBtnStyle, marginTop: '0.5rem' }}>
                  Refresh Status
                </button>
              </>
            )}
          </div>
        )}

      </div>
    </div>
  );
}

const labelStyle = {
  fontSize: '0.8rem',
  fontWeight: 600,
  color: 'var(--text-secondary)',
  textTransform: 'uppercase',
  letterSpacing: '0.04em',
  marginBottom: '0.35rem',
  display: 'block'
};

const inputStyle = {
  width: '100%',
  padding: '0.6rem 0.75rem',
  fontSize: '0.85rem',
  borderRadius: '8px',
  border: '1px solid var(--border-subtle)',
  background: 'var(--bg-primary)',
  color: 'var(--text-primary)',
  outline: 'none'
};

const actionBtnStyle = {
  borderRadius: '8px',
  padding: '0.5rem 1rem',
  fontSize: '0.8rem'
};
