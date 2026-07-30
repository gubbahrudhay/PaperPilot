'use client';

import { useState, useRef, useEffect } from 'react';
import { useRouter } from 'next/navigation';
import { 
  uploadPaper, 
  uploadPaperURL, 
  getMemoryStats, 
  triggerReflection, 
  getDashboardAnalytics,
  getPaperRecommendations
} from '@/lib/api';
import OnboardingWidget from '@/components/OnboardingWidget';

export default function HomePage() {
  const router = useRouter();
  const fileInputRef = useRef(null);
  const [dragging, setDragging] = useState(false);
  const [uploading, setUploading] = useState(false);
  const [url, setUrl] = useState('');
  const [error, setError] = useState(null);
  const [selectedFile, setSelectedFile] = useState(null);
  const [provider, setProvider] = useState('ollama');

  // Dashboard Stats State
  const [stats, setStats] = useState(null);
  const [analytics, setAnalytics] = useState(null);
  const [recommendations, setRecommendations] = useState([]);
  const [loadingStats, setLoadingStats] = useState(true);
  const [reflecting, setReflecting] = useState(false);
  const [reflectMessage, setReflectMessage] = useState('');

  useEffect(() => {
    fetchStats();
  }, []);

  const fetchStats = async () => {
    try {
      const statsData = await getMemoryStats();
      setStats(statsData);
      
      const analyticsData = await getDashboardAnalytics();
      setAnalytics(analyticsData);

      try {
        const recoData = await getPaperRecommendations();
        setRecommendations(recoData.recommendations || recoData || []);
      } catch (recoErr) {
        console.error('Failed to load paper recommendations:', recoErr);
      }
    } catch (err) {
      console.error('Failed to fetch stats:', err);
    } finally {
      setLoadingStats(false);
    }
  };

  const handleDrop = (e) => {
    e.preventDefault();
    setDragging(false);
    const file = e.dataTransfer.files[0];
    if (file) setSelectedFile(file);
  };

  const handleFileSelect = (e) => {
    const file = e.target.files[0];
    if (file) setSelectedFile(file);
  };

  const handleUploadSubmit = async () => {
    if (!selectedFile) return;
    if (!selectedFile.name.toLowerCase().endsWith('.pdf')) {
      setError('Please upload a PDF file.');
      return;
    }
    setUploading(true);
    setError(null);
    try {
      const result = await uploadPaper(selectedFile, provider);
      router.push(`/paper/${result.paper_id}`);
    } catch (err) {
      setError(err.message || 'Upload failed. Please try again.');
      setUploading(false);
    }
  };

  const handleURLSubmit = async (e) => {
    e.preventDefault();
    if (!url.trim()) return;
    setUploading(true);
    setError(null);
    try {
      const result = await uploadPaperURL(url, provider);
      router.push(`/paper/${result.paper_id}`);
    } catch (err) {
      setError(err.message || 'Failed to process URL.');
      setUploading(false);
    }
  };

  const handleManualReflect = async () => {
    setReflecting(true);
    setReflectMessage('Consolidating memories and ontology...');
    try {
      const res = await triggerReflection();
      setReflectMessage(res.message || 'Reflection cycle completed successfully!');
      fetchStats();
    } catch (err) {
      setReflectMessage(`Reflection failed: ${err.message}`);
    } finally {
      setTimeout(() => {
        setReflecting(false);
        setReflectMessage('');
      }, 5000);
    }
  };

  // Determine if populated state or empty/low-data state
  const isPopulated = stats && stats.paper_memories > 0;

  // Calculate Knowledge Score
  const totalConceptsCount = (stats?.weak_concepts?.length || 0) + (stats?.strong_concepts?.length || 0);
  const masteredCount = stats?.strong_concepts?.length || 0;
  const knowledgeScore = totalConceptsCount > 0 ? Math.round((masteredCount / totalConceptsCount) * 100) : 0;

  if (loadingStats) {
    return (
      <div style={{ display: 'flex', flexDirection: 'column', gap: '2rem', padding: '1rem 0' }}>
        <div className="loading-skeleton" style={{ height: '40px', width: '40%', marginBottom: '0.5rem' }}></div>
        <div className="loading-skeleton" style={{ height: '30px', width: '100%', marginBottom: '1rem' }}></div>
        <div className="loading-skeleton" style={{ height: '260px', width: '100%', borderRadius: '16px' }}></div>
      </div>
    );
  }

  return (
    <div style={{ display: 'flex', flexDirection: 'column', gap: '2.5rem', paddingBottom: '6rem' }}>
      
      {/* 1. Header */}
      <div>
        <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start', flexWrap: 'wrap', gap: '1rem' }}>
          <div>
            <h1 style={{ 
              fontSize: '2.5rem', 
              fontWeight: 700, 
              letterSpacing: '-1px',
              color: 'var(--text-primary)',
              lineHeight: 1.1,
              marginBottom: '0.25rem'
            }}>
              Research Brain
            </h1>
            <p style={{ color: 'var(--text-tertiary)', fontSize: '0.9rem', fontWeight: 500 }}>
              Your local knowledge graph.
            </p>
          </div>
        </div>
      </div>

      {/* Onboarding Guide for New Users */}
      {(!isPopulated || stats?.knowledge_nodes === 0) && (
        <OnboardingWidget stats={stats} />
      )}

      {/* 2. Continue Reading / Upload (Personalized Focus) */}
      <div className="card" style={{ 
        border: '1px solid var(--border-subtle)', 
        borderRadius: '16px', 
        padding: '2rem',
        background: 'var(--bg-secondary)',
        display: 'flex',
        flexDirection: 'column',
        gap: '1.5rem'
      }}>
        <div>
          <h3 style={{ fontSize: '1.15rem', fontWeight: 600, color: 'var(--text-primary)', marginBottom: '0.35rem' }}>
            {isPopulated ? 'Continue Reading' : 'Upload your first paper'}
          </h3>
          <p style={{ fontSize: '0.85rem', color: 'var(--text-secondary)' }}>
            {isPopulated ? 'Pick up where you left off.' : 'Add research papers to build your cognitive memory graph.'}
          </p>
        </div>

        {/* Drag-and-drop zone */}
        <div
          onDragOver={(e) => { e.preventDefault(); setDragging(true); }}
          onDragLeave={() => setDragging(false)}
          onDrop={handleDrop}
          onClick={() => !uploading && fileInputRef.current?.click()}
          style={{ 
            padding: '2.5rem 2rem', 
            border: '2px dashed var(--border-subtle)', 
            borderRadius: '16px', 
            textAlign: 'center',
            background: dragging ? 'rgba(0, 117, 222, 0.03)' : 'var(--bg-primary)',
            cursor: uploading ? 'not-allowed' : 'pointer',
            transition: 'all 0.15s ease'
          }}
        >
          <input
            ref={fileInputRef}
            type="file"
            accept=".pdf"
            onChange={handleFileSelect}
            style={{ display: 'none' }}
            disabled={uploading}
          />
          {uploading ? (
            <div style={{ display: 'flex', flexDirection: 'column', alignItems: 'center', gap: '0.75rem' }}>
              <div className="spinner" style={{ width: '32px', height: '32px', borderWidth: '3px' }}></div>
              <p style={{ fontSize: '0.85rem', fontWeight: 600, color: 'var(--text-primary)' }}>Analyzing paper structure...</p>
            </div>
          ) : (
            <div>
              <p style={{ fontSize: '0.85rem', fontWeight: 600, color: 'var(--text-primary)' }}>
                {selectedFile ? `Selected: ${selectedFile.name}` : 'Drag PDF here or click to select file'}
              </p>
            </div>
          )}
        </div>

        {/* Model Selection and Action Buttons */}
        <div style={{ display: 'flex', alignItems: 'center', gap: '1rem', flexWrap: 'wrap' }}>
          <select
            value={provider}
            onChange={(e) => setProvider(e.target.value)}
            disabled={uploading}
            style={{
              padding: '0.75rem 1rem',
              borderRadius: '8px',
              border: '1px solid var(--border-subtle)',
              background: 'var(--bg-primary)',
              color: 'var(--text-primary)',
              fontSize: '0.85rem'
            }}
          >
            <option value="gemini">Gemini</option>
            <option value="openai">OpenAI</option>
            <option value="ollama">Ollama</option>
          </select>

          <button
            onClick={handleUploadSubmit}
            disabled={!selectedFile || uploading}
            className="btn btn-primary"
            style={{ 
              padding: '0.75rem 1.5rem',
              fontSize: '0.85rem',
              borderRadius: 'var(--radius-full)'
            }}
          >
            {uploading ? 'Processing...' : 'Upload File'}
          </button>
        </div>

        {/* URL submit form */}
        <form onSubmit={handleURLSubmit} style={{ display: 'flex', gap: '0.75rem', flexWrap: 'wrap' }}>
          <input
            type="text"
            className="url-input"
            placeholder="arXiv URL or direct PDF link"
            value={url}
            onChange={(e) => setUrl(e.target.value)}
            disabled={uploading}
            style={{ 
              flex: 1, 
              padding: '0.75rem 1rem', 
              fontSize: '0.85rem',
              borderRadius: '16px',
              border: '1px solid var(--border-subtle)',
              background: 'var(--bg-secondary)',
              color: 'var(--text-primary)',
              minWidth: '240px'
            }}
          />
          <button
            type="submit"
            className="btn btn-primary"
            disabled={uploading || !url.trim()}
            style={{ 
              padding: '0.75rem 1.5rem',
              fontSize: '0.85rem',
              borderRadius: 'var(--radius-full)'
            }}
          >
            {uploading ? 'Processing...' : 'Add from link'}
          </button>
        </form>
        
        {error && (
          <p style={{ color: 'var(--accent-rose)', fontSize: '0.8rem', marginTop: '-0.5rem' }}>
            {error}
          </p>
        )}
      </div>

      {/* 3. Metrics Strip */}
      {!isPopulated ? (
        <div style={{ 
          borderTop: '1px solid var(--border-subtle)', 
          borderBottom: '1px solid var(--border-subtle)', 
          padding: '1rem 0',
          display: 'flex',
          gap: '2.5rem',
          color: 'var(--text-tertiary)',
          fontSize: '0.9rem',
          fontWeight: 500
        }}>
          <span>0 papers</span>
          <span>0 concepts</span>
          <span>0 projects</span>
          <span>0% mastery</span>
        </div>
      ) : (
        <div style={{ 
          display: 'grid', 
          gridTemplateColumns: 'repeat(auto-fit, minmax(200px, 1fr))', 
          gap: '1.5rem',
          margin: '0.5rem 0'
        }}>
          <div className="card" style={{ padding: '1.25rem 1.5rem', borderRadius: '16px' }}>
            <div style={{ fontSize: '1.75rem', fontWeight: 700, color: 'var(--text-primary)' }}>
              {stats?.paper_memories || 0}
            </div>
            <div style={{ fontSize: '0.8rem', color: 'var(--text-tertiary)', fontWeight: 500, marginTop: '2px' }}>
              Papers Read
            </div>
          </div>
          
          <div className="card" style={{ padding: '1.25rem 1.5rem', borderRadius: '16px' }}>
            <div style={{ fontSize: '1.75rem', fontWeight: 700, color: 'var(--text-primary)' }}>
              {stats?.concept_memories || 0}
            </div>
            <div style={{ fontSize: '0.8rem', color: 'var(--text-tertiary)', fontWeight: 500, marginTop: '2px' }}>
              Concepts Mapped
            </div>
          </div>

          <div className="card" style={{ padding: '1.25rem 1.5rem', borderRadius: '16px' }}>
            <div style={{ fontSize: '1.75rem', fontWeight: 700, color: 'var(--text-primary)' }}>
              {analytics?.projects_count || stats?.research_notes || 0}
            </div>
            <div style={{ fontSize: '0.8rem', color: 'var(--text-tertiary)', fontWeight: 500, marginTop: '2px' }}>
              Active Projects
            </div>
          </div>

          <div className="card" style={{ padding: '1.25rem 1.5rem', borderRadius: '16px', display: 'flex', flexDirection: 'column', justifyContent: 'center' }}>
            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'baseline' }}>
              <span style={{ fontSize: '1.75rem', fontWeight: 700, color: 'var(--text-primary)' }}>
                {knowledgeScore}%
              </span>
              <span style={{ fontSize: '0.8rem', color: 'var(--text-tertiary)', fontWeight: 500 }}>
                Mastery
              </span>
            </div>
            <div style={{ 
              background: 'var(--border-subtle)', 
              height: '6px', 
              borderRadius: 'var(--radius-full)', 
              width: '100%', 
              marginTop: '0.5rem',
              overflow: 'hidden'
            }}>
              <div style={{ 
                background: 'var(--accent-blue)', 
                height: '100%', 
                width: `${knowledgeScore}%`,
                borderRadius: 'var(--radius-full)',
                transition: 'width 0.8s ease-out'
              }} />
            </div>
          </div>
        </div>
      )}

      {/* 4. Memory and Reflection */}
      <div style={{ display: 'flex', flexDirection: 'column', gap: '0.5rem', marginTop: '0.5rem' }}>
        <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
          <h3 style={{ fontSize: '1.25rem', fontWeight: 600, color: 'var(--text-primary)' }}>
            Memory and Reflection
          </h3>
          <button 
            className="btn btn-secondary"
            onClick={handleManualReflect}
            disabled={reflecting || (!isPopulated && !reflecting)}
            style={{ 
              padding: '6px 14px', 
              fontSize: '0.8rem',
              borderRadius: 'var(--radius-full)'
            }}
          >
            {reflecting ? 'Consolidating...' : 'Find connections'}
          </button>
        </div>

        {!isPopulated ? (
          <p style={{ color: 'var(--text-tertiary)', fontSize: '0.85rem' }}>
            No memory nodes yet — upload papers to build your cognitive index.
          </p>
        ) : (
          <div style={{ display: 'flex', flexDirection: 'column', gap: '0.75rem' }}>
            <p style={{ color: 'var(--text-secondary)', fontSize: '0.85rem' }}>
              Consolidating duplicates and building links across {stats?.graph_nodes || 0} memory nodes and {stats?.graph_relationships || 0} connections.
            </p>
            {reflectMessage && (
              <div style={{
                background: 'rgba(0, 117, 222, 0.05)',
                border: '1px solid var(--accent-blue)',
                padding: '0.75rem 1rem',
                borderRadius: '12px',
                fontSize: '0.85rem',
                color: 'var(--text-primary)',
                alignSelf: 'flex-start'
              }}>
                {reflectMessage}
              </div>
            )}
          </div>
        )}
      </div>

      {/* 5. Learning Profile */}
      <div style={{ 
        borderTop: '1px solid var(--border-subtle)', 
        paddingTop: '2rem',
        marginTop: '0.5rem',
        display: 'grid',
        gridTemplateColumns: 'repeat(auto-fit, minmax(280px, 1fr))',
        gap: '2.5rem'
      }}>
        
        {/* Review Recommended */}
        <div>
          <h4 style={{ 
            fontSize: '0.85rem', 
            fontWeight: 700, 
            color: isPopulated && stats?.weak_concepts?.length > 0 ? 'var(--accent-amber)' : 'var(--text-tertiary)',
            textTransform: 'uppercase', 
            letterSpacing: '0.05em',
            marginBottom: '1rem'
          }}>
            Review recommended
          </h4>
          
          {!isPopulated || stats?.weak_concepts?.length === 0 ? (
            <p style={{ color: 'var(--text-muted)', fontSize: '0.85rem' }}>
              No review recommended yet. Upload and analyze papers to identify weak concepts.
            </p>
          ) : (
            <div style={{ display: 'flex', flexDirection: 'column', gap: '0.5rem' }}>
              {stats.weak_concepts.map((concept, idx) => (
                <div 
                  key={idx} 
                  style={{ 
                    background: 'var(--bg-secondary)', 
                    border: '1px solid var(--border-subtle)', 
                    padding: '0.6rem 0.8rem', 
                    borderRadius: '16px', 
                    display: 'flex', 
                    justifyContent: 'space-between', 
                    alignItems: 'center' 
                  }}
                >
                  <span style={{ fontSize: '0.85rem', fontWeight: 600, color: 'var(--text-primary)' }}>
                    {concept}
                  </span>
                  <span style={{ 
                    fontSize: '0.7rem', 
                    background: 'rgba(221, 91, 0, 0.1)', 
                    color: 'var(--accent-amber)', 
                    padding: '2px 6px', 
                    borderRadius: 'var(--radius-sm)', 
                    fontWeight: 600 
                  }}>
                    Confidence &lt; 60%
                  </span>
                </div>
              ))}
            </div>
          )}
        </div>

        {/* Mastered Concepts */}
        <div>
          <h4 style={{ 
            fontSize: '0.85rem', 
            fontWeight: 700, 
            color: isPopulated && stats?.strong_concepts?.length > 0 ? 'var(--accent-emerald)' : 'var(--text-tertiary)',
            textTransform: 'uppercase', 
            letterSpacing: '0.05em',
            marginBottom: '1rem'
          }}>
            Mastered concepts
          </h4>

          {!isPopulated || stats?.strong_concepts?.length === 0 ? (
            <p style={{ color: 'var(--text-muted)', fontSize: '0.85rem' }}>
              No concepts mastered yet. Undergo explanation passes to test your mastery.
            </p>
          ) : (
            <div style={{ display: 'flex', flexDirection: 'column', gap: '0.5rem' }}>
              {stats.strong_concepts.map((concept, idx) => (
                <div 
                  key={idx} 
                  style={{ 
                    background: 'var(--bg-secondary)', 
                    border: '1px solid var(--border-subtle)', 
                    padding: '0.6rem 0.8rem', 
                    borderRadius: '16px', 
                    display: 'flex', 
                    justifyContent: 'space-between', 
                    alignItems: 'center' 
                  }}
                >
                  <span style={{ fontSize: '0.85rem', fontWeight: 600, color: 'var(--text-primary)' }}>
                    {concept}
                  </span>
                  <span style={{ 
                    fontSize: '0.7rem', 
                    background: 'rgba(26, 174, 57, 0.1)', 
                    color: 'var(--accent-emerald)', 
                    padding: '2px 6px', 
                    borderRadius: 'var(--radius-sm)', 
                    fontWeight: 600 
                  }}>
                    Mastered
                  </span>
                </div>
              ))}
            </div>
          )}
        </div>
      </div>

      {/* Suggested Readings */}
      <div style={{ 
        borderTop: '1px solid var(--border-subtle)', 
        paddingTop: '2rem',
        marginTop: '1rem',
        display: 'flex',
        flexDirection: 'column',
        gap: '1rem'
      }}>
        <h3 style={{ fontSize: '1.15rem', fontWeight: 600, color: 'var(--text-primary)' }}>
          Suggested Readings
        </h3>
        
        {recommendations.length === 0 ? (
          <p style={{ color: 'var(--text-muted)', fontSize: '0.85rem' }}>
            Suggested readings will automatically populate here based on the papers and concepts mapped in your research library.
          </p>
        ) : (
          <div style={{ 
            display: 'grid', 
            gridTemplateColumns: 'repeat(auto-fit, minmax(280px, 1fr))', 
            gap: '1.25rem' 
          }}>
            {recommendations.map((reco, idx) => (
              <div key={idx} style={{ 
                background: 'var(--bg-secondary)', 
                padding: '1rem', 
                borderRadius: '16px', 
                border: '1px solid var(--border-subtle)',
                display: 'flex',
                justifyContent: 'space-between',
                alignItems: 'flex-start'
              }}>
                <div>
                  <div style={{ fontSize: '0.85rem', fontWeight: 600, color: 'var(--text-primary)' }}>
                    {reco.title || reco}
                  </div>
                  {(reco.description || reco.year) && (
                    <div style={{ fontSize: '0.75rem', color: 'var(--text-secondary)', marginTop: '4px' }}>
                      {reco.description || `Published: ${reco.year}`}
                    </div>
                  )}
                </div>
                <span className="badge" style={{ background: 'rgba(26, 174, 57, 0.1)', color: 'var(--accent-emerald)', padding: '2px 6px', borderRadius: '4px', fontSize: '0.7rem', fontWeight: 600 }}>
                  Recommended
                </span>
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  );
}
