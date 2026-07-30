'use client';

import { useState, useEffect } from 'react';
import Link from 'next/link';
import { 
  getProjects, 
  createProject, 
  deleteProject, 
  listPapers 
} from '@/lib/api';

export default function ProjectsPage() {
  const [projects, setProjects] = useState([]);
  const [papers, setPapers] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  // Form State
  const [title, setTitle] = useState('');
  const [description, setDescription] = useState('');
  const [selectedPaperIds, setSelectedPaperIds] = useState([]);
  const [creating, setCreating] = useState(false);
  const [showCreateForm, setShowCreateForm] = useState(false);

  // Active Project details panel state
  const [activeProject, setActiveProject] = useState(null);

  useEffect(() => {
    loadData();
  }, []);

  const loadData = async () => {
    try {
      const proj = await getProjects();
      setProjects(proj || []);
      
      const papersData = await listPapers();
      setPapers(papersData.papers || []);
    } catch (err) {
      console.error('Failed to load projects data:', err);
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  const handleCreateProject = async (e) => {
    e.preventDefault();
    if (!title.trim()) return;
    setCreating(true);
    setError(null);

    try {
      const payload = {
        title,
        description,
        papers: selectedPaperIds
      };
      const newProj = await createProject(payload);
      setProjects(prev => [...prev, newProj]);
      setActiveProject(newProj);
      
      // Reset Form
      setTitle('');
      setDescription('');
      setSelectedPaperIds([]);
      setShowCreateForm(false);
    } catch (err) {
      setError(err.message);
    } finally {
      setCreating(false);
    }
  };

  const handleDeleteProject = async (e, projectId) => {
    e.preventDefault();
    e.stopPropagation();
    if (!confirm('Are you sure you want to delete this project?')) return;

    try {
      await deleteProject(projectId);
      setProjects(prev => prev.filter(p => p.project_id !== projectId));
      if (activeProject?.project_id === projectId) {
        setActiveProject(null);
      }
    } catch (err) {
      alert('Delete failed: ' + err.message);
    }
  };

  const handlePaperToggle = (paperId) => {
    setSelectedPaperIds(prev => 
      prev.includes(paperId) ? prev.filter(id => id !== paperId) : [...prev, paperId]
    );
  };

  if (loading) {
    return (
      <div style={{ padding: '2rem 0' }}>
        <p>Loading research projects board...</p>
      </div>
    );
  }

  return (
    <div style={{ display: 'grid', gap: '2rem', paddingBottom: '4rem' }}>
      
      {/* Header */}
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start' }}>
        <div>
          <h1 style={{ fontSize: '2.2rem', fontWeight: 800, marginBottom: '0.5rem', background: 'var(--gradient-hero)', WebkitBackgroundClip: 'text', WebkitTextFillColor: 'transparent' }}>
            Research Projects
          </h1>
          <p style={{ color: 'var(--text-secondary)', fontSize: '0.95rem' }}>
            Group papers, notes, subgraphs, and timelines by research workspace topics.
          </p>
        </div>
        <button 
          className="btn btn-primary"
          onClick={() => setShowCreateForm(!showCreateForm)}
        >
          {showCreateForm ? 'Cancel' : 'Create Project'}
        </button>
      </div>

      {error && (
        <div className="card" style={{ borderColor: 'var(--accent-rose)' }}>
          <p style={{ color: 'var(--accent-rose)' }}>{error}</p>
        </div>
      )}

      {/* Grid Layout: Form / Projects list & Active Details */}
      <div style={{ display: 'grid', gridTemplateColumns: showCreateForm || activeProject ? '0.9fr 1.1fr' : '1fr', gap: '2rem', alignItems: 'start' }}>
        
        {/* Left Column: Projects List */}
        <div style={{ display: 'grid', gap: '1.25rem' }}>
          {projects.length === 0 ? (
            <div className="card" style={{ padding: '3rem 0', textAlign: 'center' }}>
              <p style={{ color: 'var(--text-secondary)', marginBottom: '1rem' }}>No projects created yet.</p>
              <button className="btn btn-secondary btn-sm" onClick={() => setShowCreateForm(true)}>Create your first project</button>
            </div>
          ) : (
            projects.map((p) => {
              const isSelected = activeProject?.project_id === p.project_id;
              return (
                <div
                  key={p.project_id}
                  onClick={() => { setActiveProject(p); setShowCreateForm(false); }}
                  className="card"
                  style={{
                    cursor: 'pointer',
                    borderColor: isSelected ? 'var(--accent-blue)' : 'var(--border-subtle)',
                    background: isSelected ? 'linear-gradient(135deg, var(--bg-secondary) 0%, rgba(30,41,59,0.3) 100%)' : 'var(--bg-secondary)',
                    transition: 'all 0.2s',
                    position: 'relative'
                  }}
                  onMouseEnter={(e) => e.currentTarget.style.borderColor = 'var(--accent-blue)'}
                  onMouseLeave={(e) => e.currentTarget.style.borderColor = isSelected ? 'var(--accent-blue)' : 'var(--border-subtle)'}
                >
                  <button
                    onClick={(e) => handleDeleteProject(e, p.project_id)}
                    style={{
                      position: 'absolute',
                      top: '1rem',
                      right: '1rem',
                      background: 'transparent',
                      border: 'none',
                      color: 'var(--text-tertiary)',
                      cursor: 'pointer',
                      fontSize: '0.8rem'
                    }}
                    title="Delete project"
                  >
                    Delete
                  </button>

                  <h3 style={{ fontSize: '1.1rem', fontWeight: 700, marginBottom: '0.5rem', paddingRight: '4rem' }}>{p.title}</h3>
                  <p style={{ fontSize: '0.85rem', color: 'var(--text-secondary)', marginBottom: '1rem', overflow: 'hidden', textOverflow: 'ellipsis', display: '-webkit-box', WebkitLineClamp: 2, WebkitBoxOrient: 'vertical' }}>
                    {p.description || 'No description provided.'}
                  </p>
                  
                  <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', fontSize: '0.75rem', color: 'var(--text-secondary)', borderTop: '1px solid var(--border-subtle)', paddingTop: '0.75rem' }}>
                    <span>Papers assigned: <strong>{p.papers?.length || 0}</strong></span>
                    <span>Created: {new Date(p.created_at).toLocaleDateString()}</span>
                  </div>
                </div>
              );
            })
          )}
        </div>

        {/* Right Column: Creation Form OR Project Details View */}
        <div>
          {/* Create Form */}
          {showCreateForm && (
            <div className="card" style={{ padding: '1.5rem', animation: 'fadeIn 0.2s ease-out' }}>
              <h3 style={{ fontSize: '1.2rem', fontWeight: 700, marginBottom: '1.25rem' }}>New Research Project</h3>
              <form onSubmit={handleCreateProject} style={{ display: 'grid', gap: '1rem' }}>
                <div>
                  <label style={{ display: 'block', fontSize: '0.8rem', color: 'var(--text-secondary)', marginBottom: '0.25rem', fontWeight: 600 }}>Project Title</label>
                  <input
                    type="text"
                    className="url-input"
                    placeholder="e.g. Agentic AI and GraphRAG"
                    value={title}
                    onChange={(e) => setTitle(e.target.value)}
                    required
                    style={{ width: '100%' }}
                  />
                </div>
                <div>
                  <label style={{ display: 'block', fontSize: '0.8rem', color: 'var(--text-secondary)', marginBottom: '0.25rem', fontWeight: 600 }}>Description</label>
                  <textarea
                    className="url-input"
                    placeholder="Scope, research questions, and notes summary..."
                    value={description}
                    onChange={(e) => setDescription(e.target.value)}
                    style={{ width: '100%', minHeight: '80px', resize: 'vertical' }}
                  />
                </div>
                <div>
                  <label style={{ display: 'block', fontSize: '0.8rem', color: 'var(--text-secondary)', marginBottom: '0.5rem', fontWeight: 600 }}>Assign Papers from Library</label>
                  <div style={{ maxHeight: '150px', overflowY: 'auto', border: '1px solid var(--border-medium)', borderRadius: 'var(--radius-sm)', padding: '0.5rem' }}>
                    {papers.length === 0 ? (
                      <p style={{ fontSize: '0.75rem', color: 'var(--text-secondary)', padding: '0.5rem' }}>No papers in library to assign.</p>
                    ) : (
                      papers.map(paper => {
                        const isChecked = selectedPaperIds.includes(paper.id);
                        return (
                          <label key={paper.id} style={{ display: 'flex', alignItems: 'center', gap: '8px', padding: '4px', fontSize: '0.8rem', cursor: 'pointer' }}>
                            <input 
                              type="checkbox" 
                              checked={isChecked} 
                              onChange={() => handlePaperToggle(paper.id)} 
                            />
                            {paper.title}
                          </label>
                        );
                      })
                    )}
                  </div>
                </div>

                <div style={{ display: 'flex', gap: '0.5rem', marginTop: '0.5rem' }}>
                  <button type="submit" className="btn btn-primary" style={{ flex: 1 }} disabled={creating || !title.trim()}>
                    {creating ? 'Creating...' : 'Create Project'}
                  </button>
                  <button type="button" className="btn btn-secondary" onClick={() => setShowCreateForm(false)}>Cancel</button>
                </div>
              </form>
            </div>
          )}

          {/* Project Details Panel */}
          {activeProject && !showCreateForm && (
            <div className="card" style={{ padding: '2rem', display: 'grid', gap: '1.5rem', animation: 'fadeIn 0.2s ease-out' }}>
              <div>
                <span style={{ fontSize: '0.7rem', background: 'rgba(59,130,246,0.15)', color: 'var(--accent-blue)', padding: '2px 8px', borderRadius: '4px', fontWeight: 600, textTransform: 'uppercase' }}>Active Workspace</span>
                <h2 style={{ fontSize: '1.5rem', fontWeight: 800, marginTop: '0.5rem' }}>{activeProject.title}</h2>
                <p style={{ fontSize: '0.9rem', color: 'var(--text-secondary)', marginTop: '0.5rem', lineHeight: 1.5 }}>
                  {activeProject.description || 'No description provided.'}
                </p>
              </div>

              {/* Papers list in active project */}
              <div>
                <h3 style={{ fontSize: '1rem', fontWeight: 700, borderBottom: '1px solid var(--border-subtle)', paddingBottom: '0.5rem', marginBottom: '0.75rem' }}>Assigned Literature</h3>
                {activeProject.papers?.length === 0 ? (
                  <p style={{ fontSize: '0.8rem', color: 'var(--text-secondary)' }}>No papers assigned. Edit project to add literature references.</p>
                ) : (
                  <div style={{ display: 'grid', gap: '0.5rem' }}>
                    {activeProject.papers.map(paperId => {
                      const paperMeta = papers.find(p => p.id === paperId);
                      return paperMeta ? (
                        <Link 
                          key={paperId} 
                          href={`/paper/${paperId}`}
                          style={{
                            display: 'flex',
                            justifyContent: 'space-between',
                            alignItems: 'center',
                            background: 'var(--bg-tertiary)',
                            padding: '0.6rem 0.8rem',
                            borderRadius: 'var(--radius-md)',
                            border: '1px solid var(--border-subtle)',
                            textDecoration: 'none',
                            color: 'inherit'
                          }}
                        >
                          <span style={{ fontSize: '0.85rem', fontWeight: 600 }}>{paperMeta.title}</span>
                          <span style={{ fontSize: '0.7rem', color: 'var(--accent-blue)' }}>Read Paper</span>
                        </Link>
                      ) : null;
                    })}
                  </div>
                )}
              </div>

              {/* Project Subgraph Button */}
              <div style={{ borderTop: '1px solid var(--border-subtle)', paddingTop: '1.25rem', display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
                <span style={{ fontSize: '0.8rem', color: 'var(--text-secondary)' }}>Created: {new Date(activeProject.created_at).toLocaleDateString()}</span>
                <Link href="/graph" className="btn btn-secondary btn-sm" style={{ textDecoration: 'none' }}>
                  View Project Subgraph
                </Link>
              </div>
            </div>
          )}

          {/* Fallback info when nothing is active */}
          {!showCreateForm && !activeProject && (
            <div className="card" style={{ padding: '4rem 2rem', textAlign: 'center', color: 'var(--text-secondary)' }}>
              <h3>No Project Selected</h3>
              <p style={{ fontSize: '0.85rem', maxWidth: '300px', margin: '0.5rem auto 0' }}>Select an existing research project from the left or create a new workspace to organize paper reference lists.</p>
            </div>
          )}
        </div>

      </div>

    </div>
  );
}
