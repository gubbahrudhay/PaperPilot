'use client';

import { useState, useEffect, useCallback, use } from 'react';
import { getPaper, getAnalysisStatus, triggerAnalysis } from '@/lib/api';
import { AGENT_NAMES, AGENT_ICONS } from '@/lib/constants';
import PassTimeline from '@/components/PassTimeline';
import Pass1View from '@/components/Pass1View';
import Pass2View from '@/components/Pass2View';
import Pass3View from '@/components/Pass3View';
import CritiquePanel from '@/components/CritiquePanel';
import ExplainSlider from '@/components/ExplainSlider';
import CitationView from '@/components/CitationView';
import ChatInterface from '@/components/ChatInterface';

export default function PaperDashboard({ params }) {
  const { id: paperId } = use(params);
  const [paperData, setPaperData] = useState(null);
  const [activeTab, setActiveTab] = useState('pass1');
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [provider, setProvider] = useState('gemini');

  const fetchPaper = useCallback(async () => {
    try {
      const data = await getPaper(paperId);
      setPaperData(data);
      if (data.provider) setProvider(data.provider);
      setLoading(false);
  
      // If still processing, poll
      if (data.status === 'processing') {
        setTimeout(fetchPaper, 3000);
      }
    } catch (err) {
      setError(err.message);
      setLoading(false);
    }
  }, [paperId]);

  useEffect(() => {
    fetchPaper();
  }, [fetchPaper]);

  const handleTriggerAgent = async (agent, params = {}) => {
    try {
      await triggerAnalysis(paperId, agent, provider, params);
      // Start polling for updates
      const poll = setInterval(async () => {
        const data = await getPaper(paperId);
        setPaperData(data);
        if (data.status !== 'processing') {
          clearInterval(poll);
        }
      }, 3000);
    } catch (err) {
      setError(err.message);
    }
  };

  if (loading) {
    return (
      <div className="dashboard">
        <div style={{ display: 'flex', flexDirection: 'column', gap: '1rem' }}>
          <div className="loading-skeleton" style={{ height: '32px', width: '60%' }}></div>
          <div className="loading-skeleton" style={{ height: '16px', width: '40%' }}></div>
          <div className="loading-skeleton" style={{ height: '200px', marginTop: '1rem' }}></div>
        </div>
      </div>
    );
  }

  if (error) {
    return (
      <div className="empty-state">
        <h2>Error loading paper</h2>
        <p>{error}</p>
      </div>
    );
  }

  const paper = paperData?.paper;
  const pass1 = paperData?.pass1;
  const pass2 = paperData?.pass2;
  const pass3 = paperData?.pass3;
  const critique = paperData?.critique;
  const explain = paperData?.explain || {};
  const citations = paperData?.citations;
  const status = paperData?.status;

  const tabs = [
    { key: 'pass1', label: 'Pass 1 — Skim', ready: !!pass1 },
    { key: 'pass2', label: 'Pass 2 — Core', ready: !!pass2 },
    { key: 'pass3', label: 'Pass 3 — Deep Dive', ready: !!pass3 },
    { key: 'critique', label: 'Critique', ready: !!critique },
    { key: 'explain', label: 'Explain', ready: Object.keys(explain).length > 0 },
    { key: 'citations', label: 'Citations', ready: !!citations },
    { key: 'chat', label: 'Chat', ready: !!paper },
  ];

  return (
    <div className="dashboard">
      {/* Header */}
      <div className="dashboard-header">
        <div>
          <h1 className="dashboard-title">{paper?.title || 'Processing...'}</h1>
          <div className="dashboard-meta">
            {paper?.authors?.length > 0 && (
              <span>Authors: {paper.authors.slice(0, 3).join(', ')}{paper.authors.length > 3 ? ` +${paper.authors.length - 3}` : ''}</span>
            )}
            {paper?.metadata?.year && <span>Year: {paper.metadata.year}</span>}
            {paper?.metadata?.num_pages > 0 && <span>Pages: {paper.metadata.num_pages} pages</span>}
            {paper?.figures?.length > 0 && <span>Figures: {paper.figures.length} figures</span>}
            {paper?.tables?.length > 0 && <span>Tables: {paper.tables.length} tables</span>}
          </div>
        </div>
        <div style={{ display: 'flex', alignItems: 'center', gap: '0.75rem' }}>
          <select
            className="provider-select"
            value={provider}
            onChange={(e) => setProvider(e.target.value)}
          >
            <option value="gemini">Gemini</option>
            <option value="openai">OpenAI</option>
            <option value="ollama">Ollama</option>
          </select>
          <span className={`status-badge ${status}`}>
            {status === 'processing' && <span className="spinner"></span>}
            {status}
          </span>
        </div>
      </div>

      {/* Pass Timeline */}
      <PassTimeline
        pass1Done={!!pass1}
        pass2Done={!!pass2}
        pass3Done={!!pass3}
        currentAgent={paperData?.current_agent}
      />

      {/* Tabs */}
      <div className="tabs">
        {tabs.map(tab => (
          <button
            key={tab.key}
            className={`tab ${activeTab === tab.key ? 'active' : ''}`}
            onClick={() => setActiveTab(tab.key)}
          >
            <span>{tab.label}</span>
            {tab.ready ? (
              <span className="tab-badge">✓</span>
            ) : (
              <span className="tab-badge pending">—</span>
            )}
          </button>
        ))}
      </div>

      {/* Tab Content */}
      <div style={{ animation: 'fadeIn 0.3s ease-out' }}>
        {activeTab === 'pass1' && (
          <Pass1View data={pass1} loading={status === 'processing' && !pass1} />
        )}
        {activeTab === 'pass2' && (
          <Pass2View
            data={pass2}
            figures={paper?.figures || []}
            paperId={paperId}
            loading={status === 'processing' && !pass2}
            isComplete={status === 'complete'}
            onTrigger={() => handleTriggerAgent('pass2')}
          />
        )}
        {activeTab === 'pass3' && (
          <Pass3View
            data={pass3}
            loading={status === 'processing' && paperData?.current_agent === 'pass3'}
            onTrigger={() => handleTriggerAgent('pass3')}
          />
        )}
        {activeTab === 'critique' && (
          <CritiquePanel
            data={critique}
            loading={status === 'processing' && paperData?.current_agent === 'critique'}
            onTrigger={() => handleTriggerAgent('critique')}
          />
        )}
        {activeTab === 'explain' && (
          <ExplainSlider
            data={explain}
            paperId={paperId}
            provider={provider}
            onTrigger={(level) => handleTriggerAgent('explain', { level })}
          />
        )}
        {activeTab === 'citations' && (
          <CitationView
            data={citations}
            loading={status === 'processing' && paperData?.current_agent === 'citations'}
            onTrigger={() => handleTriggerAgent('citations')}
          />
        )}
        {activeTab === 'chat' && (
          <ChatInterface paperId={paperId} provider={provider} />
        )}
      </div>
    </div>
  );
}
