export const EXPLAIN_LEVELS = [
  { key: 'eli5', label: 'ELI5', emoji: '', description: 'Explain like I\'m 5' },
  { key: 'highschool', label: 'High School', emoji: '', description: 'Basic science concepts' },
  { key: 'undergraduate', label: 'Undergrad', emoji: '', description: 'Standard technical level' },
  { key: 'masters', label: 'Master\'s', emoji: '', description: 'Advanced domain knowledge' },
  { key: 'phd', label: 'PhD', emoji: '', description: 'Expert research level' },
  { key: 'industry', label: 'Industry', emoji: '', description: 'Business implications' },
];

export const AGENT_NAMES = {
  document_processing: 'Document Processing',
  pass1: 'Pass 1 — Skim',
  pass2: 'Pass 2 — Core',
  pass3: 'Pass 3 — Deep Dive',
  critique: 'Critique',
  explain: 'Explain',
  citations: 'Citations',
  gap: 'Gap Analysis',
};

export const AGENT_ICONS = {
  document_processing: '',
  pass1: '',
  pass2: '',
  pass3: '',
  critique: '',
  explain: '',
  citations: '',
  gap: '',
};

export const BIAS_SEVERITY_COLORS = {
  low: '#22c55e',
  medium: '#f59e0b',
  high: '#ef4444',
};
