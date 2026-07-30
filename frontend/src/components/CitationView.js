'use client';

import { useState } from 'react';

export default function CitationView({ data, loading, onTrigger }) {
  const [selectedNode, setSelectedNode] = useState(null);

  if (loading) {
    return (
      <div className="card">
        <div style={{ display: 'flex', flexDirection: 'column', gap: '1rem', alignItems: 'center', padding: '2rem 0' }}>
          <div className="spinner" style={{ width: '48px', height: '48px', borderWidth: '3px' }}></div>
          <h3 style={{ marginTop: '1rem' }}>Citation Agent building network...</h3>
          <p style={{ color: 'var(--text-secondary)', fontSize: '0.85rem' }}>Querying Semantic Scholar and constructing directed citation graph.</p>
        </div>
      </div>
    );
  }

  if (!data) {
    return (
      <div className="card" style={{ textAlign: 'center', padding: '3rem var(--space-xl)', display: 'flex', flexDirection: 'column', alignItems: 'center', gap: '1.25rem' }}>
        <h2 style={{ fontSize: '1.4rem', fontWeight: 700 }}>Map Citation Network</h2>
        <p style={{ color: 'var(--text-secondary)', maxWidth: '550px', fontSize: '0.9rem', lineHeight: 1.6 }}>
          Build a citation mapping around this paper. The Citation Agent retrieves papers that this work references, papers that have cited it subsequently, and recommends a suggested reading order graph.
        </p>
        <button className="btn btn-primary btn-lg" onClick={onTrigger} style={{ marginTop: '0.5rem' }}>
          Map Citation Network
        </button>
      </div>
    );
  }

  const {
    references = [],
    cited_by = [],
    most_influential = [],
    reading_order = [],
    citation_graph = { nodes: [], edges: [] }
  } = data;

  // Let's build a radial layout for the SVG
  const width = 800;
  const height = 450;
  const centerX = width / 2;
  const centerY = height / 2;

  // Distribute nodes
  const nodesWithCoords = [];
  const centerNode = citation_graph.nodes?.find(n => n.type === 'current');
  const refNodes = citation_graph.nodes?.filter(n => n.type === 'reference') || [];
  const citNodes = citation_graph.nodes?.filter(n => n.type === 'citation') || [];

  // 1. Center node
  if (centerNode) {
    nodesWithCoords.push({
      ...centerNode,
      x: centerX,
      y: centerY,
      r: 20,
      color: 'var(--accent-purple)'
    });
  }

  // 2. References (left circle)
  const refRadius = 180;
  refNodes.forEach((node, index) => {
    // Distribute angles in the left hemisphere (100 to 260 degrees)
    const startAngle = 110 * (Math.PI / 180);
    const endAngle = 250 * (Math.PI / 180);
    const angle = refNodes.length > 1 
      ? startAngle + (index / (refNodes.length - 1)) * (endAngle - startAngle)
      : (startAngle + endAngle) / 2;

    nodesWithCoords.push({
      ...node,
      x: centerX + refRadius * Math.cos(angle),
      y: centerY + refRadius * Math.sin(angle),
      r: 12,
      color: 'var(--accent-blue)'
    });
  });

  // 3. Citations (right circle)
  const citRadius = 180;
  citNodes.forEach((node, index) => {
    // Distribute angles in the right hemisphere (-70 to 70 degrees)
    const startAngle = -70 * (Math.PI / 180);
    const endAngle = 70 * (Math.PI / 180);
    const angle = citNodes.length > 1
      ? startAngle + (index / (citNodes.length - 1)) * (endAngle - startAngle)
      : (startAngle + endAngle) / 2;

    nodesWithCoords.push({
      ...node,
      x: centerX + citRadius * Math.cos(angle),
      y: centerY + citRadius * Math.sin(angle),
      r: 12,
      color: 'var(--accent-emerald)'
    });
  });

  // Find edges
  const lines = (citation_graph.edges || []).map((edge, idx) => {
    const sourceNode = nodesWithCoords.find(n => n.id === edge.source);
    const targetNode = nodesWithCoords.find(n => n.id === edge.target);
    if (!sourceNode || !targetNode) return null;

    return {
      x1: sourceNode.x,
      y1: sourceNode.y,
      x2: targetNode.x,
      y2: targetNode.y,
      key: idx,
      type: edge.type
    };
  }).filter(Boolean);

  const activePaperData = selectedNode 
    ? [...references, ...cited_by].find(p => p.paper_id === selectedNode.id)
    : null;

  return (
    <div style={{ display: 'flex', flexDirection: 'column', gap: '1.5rem' }}>
      
      {/* Visual citation graph explorer */}
      <div className="card" style={{ display: 'flex', flexDirection: 'column', gap: '1rem' }}>
        <div className="section-header" style={{ marginBottom: 0 }}>
          <h3 className="section-title">Intellectual Neighborhood</h3>
          <p className="section-description">
            Visual map of references (cites <span style={{ color: 'var(--accent-blue)' }}>blue</span>) and citations (cited by <span style={{ color: 'var(--accent-emerald)' }}>green</span>). Hover and select nodes to view details.
          </p>
        </div>

        <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(320px, 1fr))', gap: '1.5rem', marginTop: '0.5rem' }}>
          
          {/* SVG Canvas */}
          <div style={{
            background: 'var(--bg-primary)',
            borderRadius: 'var(--radius-md)',
            border: '1px solid var(--border-subtle)',
            overflow: 'hidden',
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'center'
          }}>
            <svg viewBox={`0 0 ${width} ${height}`} width="100%" height="auto" style={{ maxHeight: '450px' }}>
              {/* Draw connections */}
              {lines.map((line) => (
                <line
                  key={line.key}
                  x1={line.x1}
                  y1={line.y1}
                  x2={line.x2}
                  y2={line.y2}
                  stroke="var(--border-medium)"
                  strokeWidth="1.5"
                  strokeDasharray={line.type === 'cited_by' ? '4 4' : 'none'}
                />
              ))}

              {/* Draw nodes */}
              {nodesWithCoords.map((node) => (
                <g
                  key={node.id}
                  style={{ cursor: 'pointer' }}
                  onClick={() => setSelectedNode(node)}
                >
                  <circle
                    cx={node.x}
                    cy={node.y}
                    r={node.r}
                    fill={node.color}
                    stroke="var(--bg-primary)"
                    strokeWidth="2"
                    style={{
                      transition: 'r 0.15s ease'
                    }}
                  />
                  {/* Subtle Node label on center paper */}
                  {node.type === 'current' && (
                    <text
                      x={node.x}
                      y={node.y - 25}
                      textAnchor="middle"
                      fill="var(--text-primary)"
                      fontSize="10"
                      fontWeight="bold"
                    >
                      [Current Paper]
                    </text>
                  )}
                </g>
              ))}
            </svg>
          </div>

          {/* Details Card */}
          <div className="card" style={{ display: 'flex', flexDirection: 'column', gap: '0.75rem', background: 'var(--bg-secondary)' }}>
            <h4 style={{ fontSize: '1rem', fontWeight: 600, borderBottom: '1px solid var(--border-subtle)', paddingBottom: '0.5rem' }}>
              Node Inspector
            </h4>

            {selectedNode ? (
              <div style={{ display: 'flex', flexDirection: 'column', gap: '0.75rem', animation: 'fadeIn 0.2s ease-out' }}>
                <span className="figure-label" style={{ color: selectedNode.color }}>
                  {selectedNode.type === 'current' ? 'Core Paper' : selectedNode.type === 'reference' ? 'Cited Reference' : 'Subsequent Citation'}
                </span>
                
                <h5 style={{ fontSize: '0.95rem', fontWeight: 600, color: 'var(--text-primary)', lineHeight: 1.4 }}>
                  {selectedNode.title}
                </h5>

                <div style={{ display: 'flex', gap: '0.5rem', flexWrap: 'wrap' }}>
                  <span className="tag">{selectedNode.citation_count} citations</span>
                </div>

                {activePaperData ? (
                  <>
                    {activePaperData.authors?.length > 0 && (
                      <p style={{ fontSize: '0.8rem', color: 'var(--text-secondary)' }}>
                        Authors: {activePaperData.authors.join(', ')}
                      </p>
                    )}
                    {activePaperData.abstract && (
                      <p style={{
                        fontSize: '0.8rem',
                        color: 'var(--text-tertiary)',
                        lineHeight: 1.5,
                        display: '-webkit-box',
                        WebkitLineClamp: 5,
                        WebkitBoxOrient: 'vertical',
                        overflow: 'hidden'
                      }} title={activePaperData.abstract}>
                        {activePaperData.abstract}
                      </p>
                    )}
                    {activePaperData.url && (
                      <a
                        href={activePaperData.url}
                        target="_blank"
                        rel="noreferrer"
                        className="btn btn-secondary btn-sm"
                        style={{ marginTop: '0.5rem', alignSelf: 'flex-start' }}
                      >
                        View on Semantic Scholar
                      </a>
                    )}
                  </>
                ) : (
                  selectedNode.type !== 'current' && (
                    <p style={{ fontSize: '0.8rem', color: 'var(--text-tertiary)', fontStyle: 'italic' }}>
                      Detailed metadata loading...
                    </p>
                  )
                )}
              </div>
            ) : (
              <div style={{ display: 'flex', flexDirection: 'column', alignItems: 'center', justifyContent: 'center', flex: 1, padding: '2rem 0', color: 'var(--text-tertiary)', textAlign: 'center' }}>
                <p style={{ fontSize: '0.85rem' }}>Select any circle in the citation graph to view title, authors, abstracts, and reference links.</p>
              </div>
            )}
          </div>
        </div>
      </div>

      {/* Suggested Reading Order & Influential papers split */}
      <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(320px, 1fr))', gap: '1.5rem' }}>
        
        {/* Suggested Reading Order */}
        <div className="card">
          <h3 style={{ fontSize: '1.1rem', fontWeight: 600, marginBottom: '1rem', display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
            Suggested Reading Order
          </h3>
          <p style={{ fontSize: '0.85rem', color: 'var(--text-secondary)', marginBottom: '1rem' }}>
            Topologically sorted reading path designed by the agent to acquire foundational context before diving into details.
          </p>
          <ul className="reading-order">
            {reading_order.map((item, idx) => (
              <li key={idx} style={{ borderLeftColor: item.includes('Current Paper') ? 'var(--accent-purple)' : 'var(--border-subtle)', fontWeight: item.includes('Current Paper') ? 'bold' : 'normal' }}>
                {item}
              </li>
            ))}
          </ul>
        </div>

        {/* Most Influential Related Papers */}
        <div className="card">
          <h3 style={{ fontSize: '1.1rem', fontWeight: 600, marginBottom: '1rem', display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
            Most Influential Related Papers
          </h3>
          <div style={{ display: 'flex', flexDirection: 'column', gap: '0.75rem' }}>
            {most_influential.map((paper, idx) => (
              <div key={paper.paper_id || idx} style={{ background: 'var(--bg-tertiary)', padding: '0.75rem', borderRadius: 'var(--radius-sm)', border: '1px solid var(--border-subtle)' }}>
                <h5 style={{ fontSize: '0.85rem', fontWeight: 600, color: 'var(--text-primary)', marginBottom: '0.25rem' }}>
                  {paper.title}
                </h5>
                <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', fontSize: '0.75rem', color: 'var(--text-secondary)' }}>
                  <span>Year: {paper.year || 'n.d.'}</span>
                  <span style={{ color: 'var(--accent-emerald)', fontWeight: 600 }}>{paper.citation_count} citations</span>
                </div>
              </div>
            ))}
          </div>
        </div>
      </div>

      {/* Suggested Reading Order & Influential papers split */}
      <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(320px, 1fr))', gap: '1.5rem' }}>
        
        {/* Suggested Reading Order */}
        <div className="card">
          <h3 style={{ fontSize: '1.1rem', fontWeight: 600, marginBottom: '1rem', display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
            Suggested Reading Order
          </h3>
          <p style={{ fontSize: '0.85rem', color: 'var(--text-secondary)', marginBottom: '1rem' }}>
            Topologically sorted reading path designed by the agent to acquire foundational context before diving into details.
          </p>
          <ul className="reading-order">
            {reading_order.map((item, idx) => (
              <li key={idx} style={{ borderLeftColor: item.includes('Current Paper') ? 'var(--accent-purple)' : 'var(--border-subtle)', fontWeight: item.includes('Current Paper') ? 'bold' : 'normal' }}>
                {item}
              </li>
            ))}
          </ul>
        </div>

        {/* Most Influential Related Papers */}
        <div className="card">
          <h3 style={{ fontSize: '1.1rem', fontWeight: 600, marginBottom: '1rem', display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
            Most Influential Related Papers
          </h3>
          <div style={{ display: 'flex', flexDirection: 'column', gap: '0.75rem' }}>
            {most_influential.map((paper, idx) => (
              <div key={paper.paper_id || idx} style={{ background: 'var(--bg-tertiary)', padding: '0.75rem', borderRadius: 'var(--radius-sm)', border: '1px solid var(--border-subtle)' }}>
                <h5 style={{ fontSize: '0.85rem', fontWeight: 600, color: 'var(--text-primary)', marginBottom: '0.25rem' }}>
                  {paper.title}
                </h5>
                <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', fontSize: '0.75rem', color: 'var(--text-secondary)' }}>
                  <span>Year: {paper.year || 'n.d.'}</span>
                  <span style={{ color: 'var(--accent-emerald)', fontWeight: 600 }}>{paper.citation_count} citations</span>
                </div>
              </div>
            ))}
          </div>
        </div>
      </div>

    </div>
  );
}
