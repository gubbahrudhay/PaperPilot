'use client';

import { useState, useEffect } from 'react';
import { getMemoryStats } from '@/lib/api';

export default function TimelinePage() {
  const [stats, setStats] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    async function loadStats() {
      try {
        const data = await getMemoryStats();
        setStats(data);
      } catch (err) {
        console.error('Failed to load stats:', err);
      } finally {
        setLoading(false);
      }
    }
    loadStats();
  }, []);

  // Format date helper
  const formatDate = (dateStr) => {
    try {
      const d = new Date(dateStr);
      return d.toLocaleDateString('en-US', { month: 'long', year: 'numeric', day: 'numeric' });
    } catch {
      return dateStr;
    }
  };

  const timelineEvents = stats?.timeline || [];

  return (
    <div style={{ display: 'grid', gap: '2rem', paddingBottom: '4rem' }}>
      
      {/* Page Header */}
      <div>
        <h1 style={{ fontSize: '2.2rem', fontWeight: 800, marginBottom: '0.5rem', background: 'var(--gradient-hero)', WebkitBackgroundClip: 'text', WebkitTextFillColor: 'transparent' }}>
          Research Journey Timeline
        </h1>
        <p style={{ color: 'var(--text-secondary)', fontSize: '0.95rem' }}>
          A chronological history of the scientific papers you read and the concepts you master.
        </p>
      </div>

      {/* Timeline Layout */}
      <div className="card" style={{ maxWidth: '800px', margin: '0 auto', width: '100%', position: 'relative', padding: '2rem', borderRadius: '16px' }}>
        
        {loading ? (
          <p style={{ textAlign: 'center' }}>Compiling timeline logs...</p>
        ) : timelineEvents.length === 0 ? (
          <div style={{ textAlign: 'center', padding: '3rem 1rem', color: 'var(--text-secondary)' }}>
            <h3 style={{ fontSize: '1.1rem', fontWeight: 600, color: 'var(--text-primary)', marginBottom: '0.5rem' }}>
              No Timeline Events Yet
            </h3>
            <p style={{ fontSize: '0.85rem', maxWidth: '450px', margin: '0 auto', lineHeight: 1.5 }}>
              Your chronological research milestones will automatically populate here as you upload papers, trace concepts, and build your brain network.
            </p>
          </div>
        ) : (
          <div style={{ display: 'flex', flexDirection: 'column', gap: '2.5rem', position: 'relative', paddingLeft: '2rem' }}>
            {/* Vertical connector line */}
            <div style={{
              position: 'absolute',
              top: '10px',
              bottom: '10px',
              left: '7px',
              width: '2px',
              background: 'var(--gradient-hero)',
              opacity: 0.3
            }}></div>

            {timelineEvents.map((event, index) => {
              const isPaper = event.type.toLowerCase().includes('paper') || event.type.toLowerCase().includes('document');
              return (
                <div key={index} className="timeline-item" style={{ position: 'relative', animation: `fadeIn 0.5s ease-out ${index * 0.1}s both` }}>
                  
                  {/* Bullet indicator */}
                  <div style={{
                    position: 'absolute',
                    left: '-28px',
                    top: '6px',
                    width: '14px',
                    height: '14px',
                    borderRadius: '50%',
                    background: isPaper ? 'var(--accent-blue)' : 'var(--accent-emerald)',
                    border: '3px solid var(--bg-secondary)',
                    boxShadow: 'var(--shadow-sm)'
                  }}></div>

                  {/* Card wrapper */}
                  <div style={{ background: 'var(--bg-tertiary)', padding: '1rem 1.25rem', borderRadius: '12px', border: '1px solid var(--border-subtle)' }}>
                    <div style={{ display: 'flex', justifyContent: 'space-between', flexWrap: 'wrap', gap: '0.5rem', marginBottom: '0.25rem' }}>
                      <span style={{ fontSize: '0.75rem', fontWeight: 600, color: 'var(--text-tertiary)', textTransform: 'uppercase', letterSpacing: '0.05em' }}>
                        {formatDate(event.date)}
                      </span>
                      <span style={{
                        fontSize: '0.7rem',
                        fontWeight: 700,
                        padding: '2px 8px',
                        borderRadius: 'var(--radius-sm)',
                        background: isPaper ? 'rgba(59, 130, 246, 0.1)' : 'rgba(26, 174, 57, 0.1)',
                        color: isPaper ? 'var(--accent-blue)' : 'var(--accent-emerald)'
                      }}>
                        {event.type}
                      </span>
                    </div>
                    <h3 style={{ fontSize: '0.95rem', fontWeight: 600, color: 'var(--text-primary)' }}>{event.name}</h3>
                  </div>

                </div>
              );
            })}
          </div>
        )}
      </div>

    </div>
  );
}
