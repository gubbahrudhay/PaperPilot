'use client';

import { useState, useEffect } from 'react';
import { getLearningProfile, understandConcept } from '@/lib/api';

export default function MentorPage() {
  const [profile, setProfile] = useState(null);
  const [loading, setLoading] = useState(true);
  const [updatingConcept, setUpdatingConcept] = useState('');
  const [showRoadmap, setShowRoadmap] = useState(false);

  useEffect(() => {
    fetchProfile();
  }, []);

  const fetchProfile = async () => {
    try {
      const data = await getLearningProfile();
      setProfile(data);
    } catch (err) {
      console.error('Failed to fetch learning profile:', err);
    } finally {
      setLoading(false);
    }
  };

  const handleMasterConcept = async (conceptName) => {
    setUpdatingConcept(conceptName);
    try {
      await understandConcept(conceptName);
      fetchProfile();
    } catch (err) {
      alert(`Failed to update mastery: ${err.message}`);
    } finally {
      setUpdatingConcept('');
    }
  };

  const hasData = profile && (profile.weak_concepts?.length > 0 || profile.strong_concepts?.length > 0);

  return (
    <div style={{ display: 'grid', gap: '2rem', paddingBottom: '4rem' }}>
      
      {/* Page Header */}
      <div>
        <h1 style={{ fontSize: '2.2rem', fontWeight: 800, marginBottom: '0.5rem', background: 'var(--gradient-hero)', WebkitBackgroundClip: 'text', WebkitTextFillColor: 'transparent' }}>
          Personal Research Mentor
        </h1>
        <p style={{ color: 'var(--text-secondary)', fontSize: '0.95rem' }}>
          Analyze your research journey, review weak concepts, and get automated reading recommendations from your virtual advisor.
        </p>
      </div>

      {loading ? (
        <p style={{ textAlign: 'center' }}>Analyzing learning graph...</p>
      ) : !hasData ? (
        /* Unboxed clean empty state */
        <div style={{ 
          borderTop: '1px solid var(--border-subtle)', 
          paddingTop: '2.5rem', 
          marginTop: '1rem',
          textAlign: 'center', 
          color: 'var(--text-secondary)',
          display: 'flex',
          flexDirection: 'column',
          alignItems: 'center',
          gap: '1rem'
        }}>
          <h3 style={{ fontSize: '1.2rem', fontWeight: 700, color: 'var(--text-primary)' }}>
            Mentor Dashboard Inactive
          </h3>
          <p style={{ fontSize: '0.9rem', maxWidth: '550px', lineHeight: 1.6 }}>
            No concepts mapped in your research index yet. Once you upload papers and trigger explanations, the Personal Research Mentor will trace your comprehension metrics, generate an interactive learning roadmap of prerequisites, and flag forgotten details for revision.
          </p>
        </div>
      ) : (
        <div style={{ display: 'grid', gridTemplateColumns: '1.2fr 0.8fr', gap: '2rem', alignItems: 'start' }}>
          
          {/* Mentor Advice & Roadmap */}
          <div style={{ display: 'grid', gap: '2rem' }}>
            
            {/* PhD Advisor Card */}
            <div className="card" style={{ position: 'relative', overflow: 'hidden', borderRadius: '16px' }}>
              <div style={{ position: 'absolute', top: 0, left: 0, width: '4px', height: '100%', background: 'var(--accent-purple)' }}></div>
              <h3 className="card-title" style={{ marginBottom: '1rem' }}>Virtuoso Advisor Comments</h3>
              
              <div style={{ fontSize: '0.9rem', lineHeight: 1.7, color: 'var(--text-primary)' }}>
                {profile.weak_concepts?.length > 0 ? (
                  <>
                    "I noticed you have been exploring several advanced machine learning architectures. However, your understanding of <strong>{profile.weak_concepts.join(', ')}</strong> shows lower confidence metrics. 
                    I highly recommend revisiting these foundational concepts before proceeding to deeper literature reviews. I've prepared a customized learning roadmap below."
                  </>
                ) : (
                  <>
                    "Excellent progress! Your conceptual graph looks robust, and your average confidence sits at <strong>{Math.round((profile.average_confidence || 0) * 100)}%</strong>. 
                    You have mastered all tracked prerequisites. You are well-positioned to tackle complex methodologies in deep learning."
                  </>
                )}
              </div>
            </div>

            {/* Interactive Learning Roadmap */}
            <div className="card" style={{ borderRadius: '16px' }}>
              <div className="card-header">
                <h3 className="card-title">Learning Roadmap</h3>
              </div>

              <div style={{ marginTop: '1rem' }}>
                <div style={{ display: 'flex', flexDirection: 'column', gap: '1.5rem', position: 'relative', paddingLeft: '1.5rem' }}>
                  <div style={{ position: 'absolute', top: '8px', bottom: '8px', left: '6px', width: '2px', background: 'var(--border-subtle)' }}></div>
                  
                  {/* Mastered Concept Nodes */}
                  {profile.strong_concepts?.map((concept, index) => (
                    <div key={`strong-${index}`} style={{ position: 'relative' }}>
                      <div style={{ position: 'absolute', left: '-21px', top: '4px', width: '12px', height: '12px', borderRadius: '50%', background: 'var(--accent-emerald)', border: '2px solid var(--bg-secondary)' }}></div>
                      <h4 style={{ fontSize: '0.9rem', fontWeight: 600, color: 'var(--text-primary)' }}>{concept}</h4>
                      <p style={{ fontSize: '0.8rem', color: 'var(--text-secondary)', marginTop: '0.25rem' }}>Status: Mastered</p>
                    </div>
                  ))}

                  {/* Weak Concept Nodes */}
                  {profile.weak_concepts?.map((concept, index) => (
                    <div key={`weak-${index}`} style={{ position: 'relative' }}>
                      <div style={{ position: 'absolute', left: '-21px', top: '4px', width: '12px', height: '12px', borderRadius: '50%', background: 'var(--accent-amber)', border: '2px solid var(--bg-secondary)' }}></div>
                      <h4 style={{ fontSize: '0.9rem', fontWeight: 600, color: 'var(--text-primary)' }}>{concept}</h4>
                      <p style={{ fontSize: '0.8rem', color: 'var(--text-secondary)', marginTop: '0.25rem' }}>Status: In Progress. Focus on chunks retrieval and core terms definitions.</p>
                    </div>
                  ))}
                </div>
              </div>
            </div>
          </div>

          {/* Forgotten Concepts & Revision Helper */}
          <div className="card" style={{ display: 'grid', gap: '1.5rem', alignContent: 'start', borderRadius: '16px' }}>
            <h3 className="card-title">Concept Revision Panel</h3>
            <p style={{ fontSize: '0.8rem', color: 'var(--text-secondary)' }}>
              Review concepts that need attention. Clicking "Mark as Understood" updates your mastery status.
            </p>

            <div style={{ display: 'grid', gap: '0.75rem' }}>
              {profile.weak_concepts?.length === 0 ? (
                <div style={{ textAlign: 'center', padding: '1.5rem', background: 'var(--bg-tertiary)', borderRadius: '12px' }}>
                  <p style={{ fontSize: '0.8rem', color: 'var(--text-secondary)', marginTop: '0.5rem' }}>All concepts are mastered!</p>
                </div>
              ) : (
                profile.weak_concepts?.map((concept) => (
                  <div key={concept} style={{ background: 'var(--bg-tertiary)', padding: '0.75rem', borderRadius: '12px', display: 'flex', flexDirection: 'column', gap: '0.5rem' }}>
                    <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
                      <span style={{ fontSize: '0.85rem', fontWeight: 600 }}>{concept}</span>
                      <span style={{ fontSize: '0.7rem', color: 'var(--accent-amber)', background: 'rgba(221, 91, 0, 0.1)', padding: '1px 6px', borderRadius: '4px' }}>Weak</span>
                    </div>
                    <button
                      className="btn btn-primary btn-sm"
                      onClick={() => handleMasterConcept(concept)}
                      disabled={updatingConcept === concept}
                      style={{ fontSize: '0.75rem', padding: '0.25rem', borderRadius: 'var(--radius-full)' }}
                    >
                      {updatingConcept === concept ? 'Updating...' : 'Mark as Understood'}
                    </button>
                  </div>
                ))
              )}
            </div>
          </div>
        </div>
      )}
      
    </div>
  );
}
