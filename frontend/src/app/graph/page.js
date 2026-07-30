'use client';

import { useState, useEffect, useRef } from 'react';
import { 
  getKnowledgeGraph, 
  getNodeDetails, 
  understandConcept, 
  expandGraph,
  getProjects
} from '@/lib/api';
import * as d3 from 'd3';
import { NoKnowledge } from '@/components/ErrorState';

export default function KnowledgeGraphPage() {
  const svgRef = useRef(null);
  const containerRef = useRef(null);

  // States
  const [graphData, setGraphData] = useState({ nodes: [], edges: [] });
  const [loading, setLoading] = useState(true);
  const [selectedNode, setSelectedNode] = useState(null);
  const [selectedNodeDetails, setSelectedNodeDetails] = useState(null);
  const [loadingDetails, setLoadingDetails] = useState(false);
  const [updatingMastery, setUpdatingMastery] = useState(false);
  
  // Layout and Coloring preferences
  const [layoutMode, setLayoutMode] = useState('force'); // force, radial, circle, timeline
  const [colorMode, setColorMode] = useState('category'); // category, confidence (heatmap)
  
  // Filters
  const [searchQuery, setSearchQuery] = useState('');
  const [autocompleteSuggestions, setAutocompleteSuggestions] = useState([]);
  const [typeFilters, setTypeFilters] = useState({
    Concept: true,
    Paper: true,
    Method: true,
    Dataset: true,
    Author: true
  });
  const [minConfidence, setMinConfidence] = useState(0);
  const [selectedProject, setSelectedProject] = useState('global');
  const [projectsList, setProjectsList] = useState([]);

  // AI-Powered Bridging Exploration
  const [aiQuery, setAiQuery] = useState('');
  const [aiResult, setAiResult] = useState('');
  const [aiSearching, setAiSearching] = useState(false);
  const [highlightedNodes, setHighlightedNodes] = useState([]);

  // Hackathon Showcase Growth Simulator
  const [showcaseMode, setShowcaseMode] = useState(false);
  const [showcaseStep, setShowcaseStep] = useState(0);
  const [showcaseText, setShowcaseText] = useState('');
  const [showcaseActive, setShowcaseActive] = useState(false);

  // D3 force simulation ref
  const simulationRef = useRef(null);

  useEffect(() => {
    loadInitialData();
  }, []);

  const loadInitialData = async () => {
    try {
      const data = await getKnowledgeGraph();
      if (data && data.nodes && data.nodes.length > 0) {
        setGraphData(data);
      } else {
        setGraphData({ nodes: [], edges: [] });
      }

      const proj = await getProjects();
      setProjectsList(proj || []);
    } catch (err) {
      console.error('Failed to load knowledge graph:', err);
      setGraphData({ nodes: [], edges: [] });
    } finally {
      setLoading(false);
    }
  };

  // Node details loader
  useEffect(() => {
    if (!selectedNode) return;
    async function loadDetails() {
      setLoadingDetails(true);
      try {
        const details = await getNodeDetails(selectedNode.id);
        setSelectedNodeDetails(details);
      } catch (err) {
        console.error('Failed to fetch details for node:', selectedNode.id, err);
        // Fallback detail
        setSelectedNodeDetails({
          name: selectedNode.name,
          type: selectedNode.type,
          confidence: selectedNode.confidence || 0.5,
          description: selectedNode.description || 'Long-term concept indexed in your Research Brain.',
          connections: []
        });
      } finally {
        setLoadingDetails(false);
      }
    }
    loadDetails();
  }, [selectedNode]);

  // Autocomplete filter handler
  const handleSearchChange = (val) => {
    setSearchQuery(val);
    if (!val.trim()) {
      setAutocompleteSuggestions([]);
      return;
    }
    const filtered = graphData.nodes
      .filter(n => n.name.toLowerCase().includes(val.toLowerCase()))
      .slice(0, 5);
    setAutocompleteSuggestions(filtered);
  };

  const handleSelectAutocomplete = (node) => {
    setSelectedNode(node);
    setSearchQuery(node.name);
    setAutocompleteSuggestions([]);
    
    // Animate viewport center focus on selected node
    if (svgRef.current) {
      const svg = d3.select(svgRef.current);
      const targetNode = svg.selectAll('g.node-group').filter(d => d.id === node.id);
      if (!targetNode.empty()) {
        targetNode.transition().duration(800)
          .attr('transform', `translate(250, 200) scale(1.3)`);
      }
    }
  };

  const handleUnderstand = async (conceptName) => {
    setUpdatingMastery(true);
    try {
      await understandConcept(conceptName);
      loadInitialData();
      if (selectedNodeDetails) {
        setSelectedNodeDetails(prev => prev ? { ...prev, confidence: 0.95, mastery: true } : null);
      }
    } catch (err) {
      alert(`Failed to update mastery: ${err.message}`);
    } finally {
      setUpdatingMastery(false);
    }
  };

  // AI exploratory path bridging
  const handleAIQuerySubmit = async (e) => {
    e.preventDefault();
    if (!aiQuery.trim()) return;
    setAiSearching(true);
    setAiResult('');
    setHighlightedNodes([]);

    try {
      const res = await chatWithMentor(
        `Ground your answer on our knowledge graph connections. Explain which concepts, papers, or researchers bridge the gap or connect these entities: ${aiQuery}`,
        [],
        'gemini'
      );
      setAiResult(res.response);

      // Simple keyword matching to highlight matching nodes in the SVG view
      const matched = graphData.nodes.filter(node => 
        aiQuery.toLowerCase().includes(node.name.toLowerCase()) ||
        res.response.toLowerCase().includes(node.name.toLowerCase())
      );
      setHighlightedNodes(matched.map(m => m.id));
    } catch (err) {
      setAiResult('Bridging exploration failed: ' + err.message);
    } finally {
      setAiSearching(false);
    }
  };

  // Showcase simulation handler
  const runShowcaseIngestion = () => {
    if (showcaseActive) return;
    setShowcaseMode(true);
    setShowcaseActive(true);
    setShowcaseStep(1);
    setShowcaseText('Step 1: Uploading PDF document: "GraphRAG & Agentic Systems"...');

    // Simulate pipeline stage step animations
    setTimeout(() => {
      setShowcaseStep(2);
      setShowcaseText('Step 2: Extracting structural text, figures, and technical terms...');
      // Insert mock paper node
      const paperNode = { id: 'temp_paper', name: 'GraphRAG & Agents', type: 'Paper', x: 250, y: 80, confidence: 1.0, isTemp: true };
      setGraphData(prev => ({
        nodes: [...prev.nodes, paperNode],
        edges: prev.edges
      }));
    }, 3000);

    setTimeout(() => {
      setShowcaseStep(3);
      setShowcaseText('Step 3: Drawing semantic relationships from parsing context...');
      // Link to temp nodes
      const tempConcept = { id: 'temp_concept', name: 'Agent Reasoning', type: 'Concept', x: 350, y: 150, confidence: 0.4, isTemp: true };
      setGraphData(prev => ({
        nodes: [...prev.nodes, tempConcept],
        edges: [
          ...prev.edges,
          { id: 'temp_edge_1', source: 'temp_paper', target: 'temp_concept', relationship: 'introduces', isTemp: true },
          { id: 'temp_edge_2', source: 'temp_concept', target: 'node_4', relationship: 'requires', isTemp: true }
        ]
      }));
    }, 6000);

    setTimeout(() => {
      setShowcaseStep(4);
      setShowcaseText('Step 4: Running Cognitive Reflection loop to cluster duplicates...');
      // Merge temp concept coordinate closer
    }, 9000);

    setTimeout(() => {
      setShowcaseStep(5);
      setShowcaseText('Step 5: Graph ontology updated! Knowledge Score increased +5%.');
    }, 12000);

    setTimeout(() => {
      // Cleanup temp nodes and reset
      setShowcaseActive(false);
      setShowcaseStep(0);
      setShowcaseText('');
      loadInitialData();
    }, 16000);
  };

  // Node Color Helper
  const getNodeColor = (node) => {
    const isHighlighted = highlightedNodes.includes(node.id);
    if (isHighlighted) return '#38bdf8'; // Sky blue highlight

    if (colorMode === 'confidence') {
      const conf = node.confidence || 0.5;
      if (conf >= 0.8) return '#1aae39'; // Green: Mastered
      if (conf >= 0.5) return '#dd5b00'; // Yellow: Medium
      return '#ff64c8'; // Pink/Red: Weak
    }

    switch (node.type.toLowerCase()) {
      case 'paper':
        return '#0075de'; // Notion Blue
      case 'method':
        return '#d6b6f6'; // Sticker Purple
      case 'author':
        return '#ff64c8'; // Sticker Pink
      case 'dataset':
        return '#2a9d99'; // Sticker Teal
      default:
        return '#1aae39'; // Sticker Green
    }
  };

  // Render D3 Simulation
  useEffect(() => {
    if (!svgRef.current || loading) return;

    // Filter nodes
    const filteredNodes = graphData.nodes.filter(node => {
      const typeMatch = typeFilters[node.type] || typeFilters['Concept'];
      const confMatch = (node.confidence || 0) >= minConfidence;
      return typeMatch && confMatch;
    });

    const filteredEdges = graphData.edges.filter(edge => {
      const sourceId = typeof edge.source === 'object' ? edge.source.id : edge.source;
      const targetId = typeof edge.target === 'object' ? edge.target.id : edge.target;
      return filteredNodes.some(n => n.id === sourceId) && filteredNodes.some(n => n.id === targetId);
    });

    const svg = d3.select(svgRef.current);
    svg.selectAll('*').remove(); // Reset

    const width = containerRef.current?.clientWidth || 500;
    const height = 400;

    // Add marker defs for links arrows
    svg.append('defs').append('marker')
      .attr('id', 'arrow')
      .attr('viewBox', '0 0 10 10')
      .attr('refX', 22)
      .attr('refY', 5)
      .attr('markerWidth', 6)
      .attr('markerHeight', 6)
      .attr('orient', 'auto-start-reverse')
      .append('path')
      .attr('d', 'M 0 0 L 10 5 L 0 10 z')
      .attr('fill', 'var(--border-medium)');

    // Zoom/Pan setup
    const g = svg.append('g').attr('class', 'zoom-g');
    const zoom = d3.zoom()
      .scaleExtent([0.3, 3])
      .on('zoom', (event) => {
        g.attr('transform', event.transform);
      });
    svg.call(zoom);

    // Apply layout positions
    if (layoutMode === 'circle') {
      filteredNodes.forEach((node, i) => {
        const angle = (i / filteredNodes.length) * 2 * Math.PI;
        node.x = width / 2 + 130 * Math.cos(angle);
        node.y = height / 2 + 130 * Math.sin(angle);
      });
    } else if (layoutMode === 'radial') {
      filteredNodes.forEach((node, i) => {
        const radialRank = node.type === 'Paper' ? 60 : (node.confidence >= 0.7 ? 120 : 180);
        const angle = (i / filteredNodes.length) * 2 * Math.PI;
        node.x = width / 2 + radialRank * Math.cos(angle);
        node.y = height / 2 + radialRank * Math.sin(angle);
      });
    } else if (layoutMode === 'timeline') {
      filteredNodes.forEach((node, i) => {
        node.x = 60 + (i / filteredNodes.length) * (width - 120);
        node.y = height / 2 + (i % 2 === 0 ? -40 : 40);
      });
    }

    // Force simulation
    const simulation = d3.forceSimulation(filteredNodes)
      .force('link', d3.forceLink(filteredEdges).id(d => d.id).distance(100))
      .force('charge', d3.forceManyBody().strength(-150))
      .force('center', d3.forceCenter(width / 2, height / 2))
      .force('collision', d3.forceCollide().radius(25));

    if (layoutMode !== 'force') {
      // Disable force physics if other layout chosen
      simulation.stop();
    }

    simulationRef.current = simulation;

    // Draw Links
    const link = g.append('g')
      .selectAll('line')
      .data(filteredEdges)
      .enter()
      .append('line')
      .attr('stroke', 'var(--border-medium)')
      .attr('stroke-width', 1.5)
      .attr('marker-end', 'url(#arrow)');

    // Draw Nodes
    const node = g.append('g')
      .selectAll('g.node-group')
      .data(filteredNodes)
      .enter()
      .append('g')
      .attr('class', 'node-group')
      .style('cursor', 'pointer')
      .on('click', (event, d) => {
        setSelectedNode(d);
      })
      .call(d3.drag()
        .on('start', dragstarted)
        .on('drag', dragged)
        .on('end', dragended)
      );

    // Selected highlight halo
    node.append('circle')
      .attr('r', 18)
      .attr('fill', 'none')
      .attr('stroke', d => getNodeColor(d))
      .attr('stroke-width', 2)
      .style('opacity', d => selectedNode?.id === d.id ? 0.6 : 0)
      .style('animation', 'pulse-glow 2s infinite');

    // Node body circle
    node.append('circle')
      .attr('r', 12)
      .attr('fill', d => getNodeColor(d))
      .style('filter', d => selectedNode?.id === d.id ? 'drop-shadow(0 0 6px currentColor)' : 'none')
      .style('opacity', 0.9);

    // Node Label
    node.append('text')
      .attr('dy', 24)
      .attr('fill', d => selectedNode?.id === d.id ? 'var(--text-primary)' : 'var(--text-secondary)')
      .attr('font-size', '9px')
      .attr('font-weight', d => selectedNode?.id === d.id ? '700' : '500')
      .attr('text-anchor', 'middle')
      .text(d => d.name);

    // Ticks
    simulation.on('tick', () => {
      link
        .attr('x1', d => d.source.x)
        .attr('y1', d => d.source.y)
        .attr('x2', d => d.target.x)
        .attr('y2', d => d.target.y);

      node
        .attr('transform', d => `translate(${d.x}, ${d.y})`);
    });

    // Drag handlers
    function dragstarted(event, d) {
      if (layoutMode !== 'force') return;
      if (!event.active) simulation.alphaTarget(0.3).restart();
      d.fx = d.x;
      d.fy = d.y;
    }

    function dragged(event, d) {
      if (layoutMode !== 'force') return;
      d.fx = event.x;
      d.fy = event.y;
    }

    function dragended(event, d) {
      if (layoutMode !== 'force') return;
      if (!event.active) simulation.alphaTarget(0);
      d.fx = null;
      d.fy = null;
    }

    return () => {
      simulation.stop();
    };
  }, [graphData, layoutMode, colorMode, typeFilters, minConfidence, selectedNode, highlightedNodes]);

  if (loading) {
    return (
      <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'center', height: '100vh' }}>
        <div className="spinner" style={{ width: '40px', height: '40px', borderWidth: '4px' }}></div>
      </div>
    );
  }

  if (!graphData.nodes || graphData.nodes.length === 0) {
    return <NoKnowledge />;
  }

  return (
    <div style={{ display: 'grid', gap: '2rem', paddingBottom: '4rem' }}>
      
      {/* Header */}
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start', flexWrap: 'wrap', gap: '1rem' }}>
        <div>
          <h1 style={{ fontSize: '2.2rem', fontWeight: 800, marginBottom: '0.5rem', background: 'var(--gradient-hero)', WebkitBackgroundClip: 'text', WebkitTextFillColor: 'transparent' }}>
            Research Knowledge Graph
          </h1>
          <p style={{ color: 'var(--text-secondary)', fontSize: '0.95rem' }}>
            Explore technical concepts, papers, and authors indexed in your Research Brain.
          </p>
        </div>
        <div style={{ display: 'flex', gap: '0.75rem' }}>
          <button 
            className={`btn ${showcaseMode ? 'btn-primary' : 'btn-secondary'}`}
            onClick={runShowcaseIngestion}
            disabled={showcaseActive}
          >
            {showcaseActive ? 'Simulating Ingestion...' : 'Hackathon Showcase Ingestion'}
          </button>
        </div>
      </div>

      {/* Showcase Status message bar */}
      {showcaseActive && (
        <div style={{
          background: 'rgba(99, 102, 241, 0.12)',
          border: '1px solid var(--accent-purple)',
          padding: '1rem',
          borderRadius: 'var(--radius-md)',
          fontSize: '0.9rem',
          fontWeight: 600,
          color: 'var(--text-primary)',
          display: 'flex',
          alignItems: 'center',
          gap: '1rem',
          animation: 'pulse-glow 2.5s infinite'
        }}>
          <div className="spinner" style={{ width: '20px', height: '20px', borderLeftColor: 'var(--accent-purple)' }}></div>
          {showcaseText}
        </div>
      )}

      {/* Control Tools Panel */}
      <div className="card" style={{ display: 'grid', gridTemplateColumns: '1fr 1.2fr 0.8fr', gap: '1.5rem', padding: '1rem 1.5rem' }}>
        
        {/* Swappers and Colors */}
        <div>
          <div style={{ fontSize: '0.75rem', color: 'var(--text-secondary)', marginBottom: '0.5rem', fontWeight: 600 }}>Graph Layout Mode</div>
          <div style={{ display: 'flex', gap: '0.25rem', background: 'var(--bg-tertiary)', padding: '4px', borderRadius: '6px' }}>
            {['force', 'radial', 'circle', 'timeline'].map((mode) => (
              <button
                key={mode}
                onClick={() => setLayoutMode(mode)}
                style={{
                  flex: 1,
                  background: layoutMode === mode ? 'var(--bg-secondary)' : 'transparent',
                  border: 'none',
                  color: layoutMode === mode ? 'var(--text-primary)' : 'var(--text-secondary)',
                  padding: '6px',
                  borderRadius: '4px',
                  fontSize: '0.75rem',
                  fontWeight: 600,
                  textTransform: 'capitalize',
                  cursor: 'pointer'
                }}
              >
                {mode}
              </button>
            ))}
          </div>
          
          <div style={{ display: 'flex', gap: '1rem', marginTop: '1rem', alignItems: 'center' }}>
            <span style={{ fontSize: '0.75rem', color: 'var(--text-secondary)', fontWeight: 600 }}>Color Mode:</span>
            <label style={{ display: 'flex', alignItems: 'center', gap: '4px', fontSize: '0.75rem', cursor: 'pointer' }}>
              <input type="radio" checked={colorMode === 'category'} onChange={() => setColorMode('category')} /> Type
            </label>
            <label style={{ display: 'flex', alignItems: 'center', gap: '4px', fontSize: '0.75rem', cursor: 'pointer' }}>
              <input type="radio" checked={colorMode === 'confidence'} onChange={() => setColorMode('confidence')} /> Heatmap (Confidence)
            </label>
          </div>
        </div>

        {/* Filters */}
        <div style={{ borderLeft: '1px solid var(--border-subtle)', paddingLeft: '1.5rem' }}>
          <div style={{ fontSize: '0.75rem', color: 'var(--text-secondary)', marginBottom: '0.5rem', fontWeight: 600 }}>Filter Nodes by Type</div>
          <div style={{ display: 'flex', gap: '1rem', flexWrap: 'wrap' }}>
            {Object.keys(typeFilters).map(type => (
              <label key={type} style={{ display: 'flex', alignItems: 'center', gap: '4px', fontSize: '0.75rem', cursor: 'pointer' }}>
                <input 
                  type="checkbox" 
                  checked={typeFilters[type]} 
                  onChange={(e) => setTypeFilters(prev => ({ ...prev, [type]: e.target.checked }))} 
                />
                {type}
              </label>
            ))}
          </div>
          
          <div style={{ display: 'flex', alignItems: 'center', gap: '1rem', marginTop: '0.75rem' }}>
            <span style={{ fontSize: '0.75rem', color: 'var(--text-secondary)', fontWeight: 600 }}>Confidence &gt;:</span>
            <input 
              type="range" 
              min="0" 
              max="0.9" 
              step="0.1" 
              value={minConfidence} 
              onChange={(e) => setMinConfidence(parseFloat(e.target.value))} 
              style={{ width: '100px' }} 
            />
            <span style={{ fontSize: '0.75rem', fontWeight: 700, color: 'var(--accent-emerald)' }}>{Math.round(minConfidence * 100)}%</span>
          </div>
        </div>

        {/* Autocomplete Search */}
        <div style={{ borderLeft: '1px solid var(--border-subtle)', paddingLeft: '1.5rem', position: 'relative' }}>
          <div style={{ fontSize: '0.75rem', color: 'var(--text-secondary)', marginBottom: '0.5rem', fontWeight: 600 }}>Search Graph Nodes</div>
          <input
            type="text"
            className="url-input"
            placeholder="Type concept or paper name..."
            value={searchQuery}
            onChange={(e) => handleSearchChange(e.target.value)}
            style={{ width: '100%', padding: '6px 10px', fontSize: '0.8rem' }}
          />
          {autocompleteSuggestions.length > 0 && (
            <ul style={{
              position: 'absolute',
              top: '100%',
              left: '1.5rem',
              right: 0,
              background: 'var(--bg-secondary)',
              border: '1px solid var(--border-medium)',
              borderRadius: 'var(--radius-sm)',
              listStyle: 'none',
              padding: 0,
              margin: '2px 0 0',
              zIndex: 100
            }}>
              {autocompleteSuggestions.map((node) => (
                <li
                  key={node.id}
                  onClick={() => handleSelectAutocomplete(node)}
                  style={{
                    padding: '8px 12px',
                    fontSize: '0.8rem',
                    cursor: 'pointer',
                    borderBottom: '1px solid var(--border-subtle)'
                  }}
                  onMouseEnter={(e) => e.target.style.background = 'rgba(0,0,0,0.04)'}
                  onMouseLeave={(e) => e.target.style.background = 'transparent'}
                >
                  {node.name} <span style={{ fontSize: '0.65rem', color: 'var(--text-secondary)' }}>({node.type})</span>
                </li>
              ))}
            </ul>
          )}
        </div>
      </div>

      {/* Main Grid: Workspace & Detail Sidebar */}
      <div style={{ display: 'grid', gridTemplateColumns: '1.4fr 0.6fr', gap: '2rem', alignItems: 'stretch' }}>
        
        {/* Left Column: Interactive D3 Graph Workspace + AI Exploration */}
        <div style={{ display: 'grid', gap: '1.5rem' }}>
          
          <div className="card" ref={containerRef} style={{ padding: 0, height: '400px', background: 'var(--bg-secondary)', position: 'relative', overflow: 'hidden' }}>
            <svg ref={svgRef} width="100%" height="100%"></svg>
            
            {/* Visual Legend */}
            <div style={{ 
              position: 'absolute', 
              bottom: '1rem', 
              left: '1rem', 
              display: 'flex', 
              gap: '1rem', 
              fontSize: '0.7rem', 
              color: 'var(--text-secondary)',
              background: 'rgba(255,255,255,0.9)',
              padding: '6px 12px',
              borderRadius: '6px',
              border: '1px solid var(--border-subtle)'
            }}>
              <div><span style={{ display: 'inline-block', width: '8px', height: '8px', borderRadius: '50%', background: '#1aae39', marginRight: '4px' }}></span>Concept</div>
              <div><span style={{ display: 'inline-block', width: '8px', height: '8px', borderRadius: '50%', background: '#0075de', marginRight: '4px' }}></span>Paper</div>
              <div><span style={{ display: 'inline-block', width: '8px', height: '8px', borderRadius: '50%', background: '#d6b6f6', marginRight: '4px' }}></span>Method</div>
              <div><span style={{ display: 'inline-block', width: '8px', height: '8px', borderRadius: '50%', background: '#2a9d99', marginRight: '4px' }}></span>Dataset</div>
              <div><span style={{ display: 'inline-block', width: '8px', height: '8px', borderRadius: '50%', background: '#ff64c8', marginRight: '4px' }}></span>Author</div>
            </div>
          </div>

          {/* AI-Powered Bridging Exploration */}
          <div className="card" style={{ padding: '1.5rem' }}>
            <h3 style={{ fontSize: '1rem', fontWeight: 700, marginBottom: '0.5rem', display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
              AI-Powered Graph Exploration
            </h3>
            <p style={{ fontSize: '0.8rem', color: 'var(--text-secondary)', marginBottom: '1rem' }}>
              Find bridging links between research fields or retrieve subgraphs. Example: "Find concepts connecting Transformers and GraphRAG".
            </p>
            <form onSubmit={handleAIQuerySubmit} style={{ display: 'flex', gap: '0.5rem' }}>
              <input
                type="text"
                className="url-input"
                placeholder="Ask how concepts or papers connect..."
                value={aiQuery}
                onChange={(e) => setAiQuery(e.target.value)}
                style={{ flex: 1, padding: '8px 12px', fontSize: '0.85rem' }}
              />
              <button type="submit" className="btn btn-primary" disabled={aiSearching || !aiQuery.trim()}>
                {aiSearching ? 'Searching...' : 'Explore Paths'}
              </button>
            </form>
            {aiResult && (
              <div style={{
                background: 'var(--bg-tertiary)',
                border: '1px solid var(--border-subtle)',
                padding: '1rem',
                borderRadius: 'var(--radius-md)',
                marginTop: '1rem',
                fontSize: '0.85rem',
                lineHeight: 1.5
              }}>
                <strong>Bridging Analysis:</strong>
                <p style={{ marginTop: '0.5rem', color: 'var(--text-secondary)' }}>{aiResult}</p>
              </div>
            )}
          </div>
        </div>

        {/* Right Column: Node Details Panel & tabbed widgets */}
        <div className="card" style={{ display: 'flex', flexDirection: 'column', height: '540px', overflowY: 'auto' }}>
          {selectedNode ? (
            <div style={{ display: 'grid', gap: '1.25rem' }}>
              <div>
                <span style={{
                  fontSize: '0.65rem',
                  fontWeight: 700,
                  padding: '2px 8px',
                  borderRadius: '4px',
                  background: 'rgba(99, 102, 241, 0.15)',
                  color: 'var(--accent-purple)',
                  textTransform: 'uppercase'
                }}>
                  {selectedNode.type}
                </span>
                <h3 style={{ fontSize: '1.3rem', fontWeight: 700, marginTop: '0.5rem', color: 'var(--text-primary)' }}>
                  {selectedNode.name}
                </h3>
              </div>

              <div>
                <h4 style={{ fontSize: '0.8rem', color: 'var(--text-secondary)', marginBottom: '0.25rem', fontWeight: 600 }}>Definition / Concept Scope</h4>
                <p style={{ fontSize: '0.85rem', lineHeight: 1.5, color: 'var(--text-primary)' }}>
                  {selectedNodeDetails?.description || selectedNode.description || 'Concept indexed inside Cognee memory graph.'}
                </p>
              </div>

              {selectedNode.type !== 'Paper' && (
                <div>
                  <h4 style={{ fontSize: '0.8rem', color: 'var(--text-secondary)', marginBottom: '0.25rem', fontWeight: 600 }}>Confidence score</h4>
                  <div style={{ display: 'flex', alignItems: 'center', gap: '0.75rem', marginTop: '0.25rem' }}>
                    <div style={{ flex: 1, height: '6px', background: 'var(--bg-tertiary)', borderRadius: 'var(--radius-full)', overflow: 'hidden' }}>
                      <div style={{
                        height: '100%',
                        width: `${Math.round((selectedNodeDetails?.confidence || selectedNode.confidence || 0.5) * 100)}%`,
                        background: 'var(--accent-emerald)',
                        borderRadius: 'var(--radius-full)'
                      }}></div>
                    </div>
                    <span style={{ fontSize: '0.8rem', fontWeight: 700, color: 'var(--accent-emerald)' }}>
                      {Math.round((selectedNodeDetails?.confidence || selectedNode.confidence || 0.5) * 100)}%
                    </span>
                  </div>
                </div>
              )}

              {/* Node Relationships Connections */}
              {selectedNodeDetails?.connections?.length > 0 && (
                <div>
                  <h4 style={{ fontSize: '0.8rem', color: 'var(--text-secondary)', marginBottom: '0.5rem', fontWeight: 600 }}>Semantic Connections</h4>
                  <div style={{ display: 'flex', flexDirection: 'column', gap: '0.4rem' }}>
                    {selectedNodeDetails.connections.map((c, idx) => (
                      <div key={idx} style={{ fontSize: '0.75rem', background: 'var(--bg-tertiary)', padding: '6px 10px', borderRadius: '4px', border: '1px solid var(--border-subtle)' }}>
                        {c.from ? (
                          <span>from <strong>{c.from}</strong></span>
                        ) : (
                          <span>to <strong>{c.to}</strong></span>
                        )}
                      </div>
                    ))}
                  </div>
                </div>
              )}

              {/* Mastery Action Button */}
              {selectedNode.type !== 'Paper' && !selectedNodeDetails?.mastery && (
                <div style={{ marginTop: '1rem' }}>
                  <button
                    className="btn btn-primary"
                    onClick={() => handleUnderstand(selectedNode.name)}
                    disabled={updatingMastery}
                    style={{ width: '100%' }}
                  >
                    {updatingMastery ? 'Updating Mastery...' : 'Mark as Understood'}
                  </button>
                </div>
              )}
            </div>
          ) : (
            <div style={{ display: 'flex', flexDirection: 'column', alignItems: 'center', justifyContent: 'center', height: '100%', color: 'var(--text-secondary)', textAlign: 'center', padding: '2rem' }}>
              <h3>Explore Memory Graph</h3>
              <p style={{ fontSize: '0.8rem', maxWidth: '240px', marginTop: '0.25rem' }}>Select a node in the graph workspace to retrieve detailed semantic relationships, confidence, and provenance.</p>
            </div>
          )}
        </div>

      </div>

    </div>
  );
}
