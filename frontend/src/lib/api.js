const API_BASE = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8080/api/v1';

// Helper to attach authorization token stored in localStorage
function getAuthToken() {
  if (typeof window !== 'undefined') {
    return localStorage.getItem('auth_token');
  }
  return null;
}

// Wrapper around window.fetch to automatically include headers
async function authFetch(url, options = {}) {
  const token = getAuthToken();
  const headers = { ...options.headers };
  
  if (token) {
    headers['Authorization'] = `Bearer ${token}`;
  }
  
  return fetch(url, {
    ...options,
    headers,
  });
}

/**
 * Register a new user profile.
 */
export async function registerUser(email, password, name) {
  const res = await fetch(`${API_BASE}/auth/register`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ email, password, name }),
  });
  if (!res.ok) {
    const err = await res.json().catch(() => ({ detail: 'Registration failed' }));
    throw new Error(err.detail || 'Registration failed');
  }
  const data = await res.json();
  if (typeof window !== 'undefined' && data.id) {
    localStorage.setItem('auth_token', data.id);
    localStorage.setItem('user_name', data.name || '');
    localStorage.setItem('user_email', data.email || '');
    localStorage.setItem('user_avatar', data.avatar || '');
  }
  return data;
}

/**
 * Authenticate credentials.
 */
export async function loginUser(email, password) {
  const res = await fetch(`${API_BASE}/auth/login`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ email, password }),
  });
  if (!res.ok) {
    const err = await res.json().catch(() => ({ detail: 'Login failed' }));
    throw new Error(err.detail || 'Login failed');
  }
  const data = await res.json();
  if (typeof window !== 'undefined' && data.id) {
    localStorage.setItem('auth_token', data.id);
    localStorage.setItem('user_name', data.name || '');
    localStorage.setItem('user_email', data.email || '');
    localStorage.setItem('user_avatar', data.avatar || '');
  }
  return data;
}

/**
 * Clear cached session settings.
 */
export async function logoutUser() {
  if (typeof window !== 'undefined') {
    localStorage.removeItem('auth_token');
    localStorage.removeItem('user_name');
    localStorage.removeItem('user_email');
    localStorage.removeItem('user_avatar');
  }
  try {
    await fetch(`${API_BASE}/auth/logout`, { method: 'POST' });
  } catch (err) {
    // Ignore offline/logout errors
  }
}

/**
 * Retrieve active user info.
 */
export async function getMe() {
  const res = await authFetch(`${API_BASE}/auth/me`);
  if (!res.ok) throw new Error('Not authenticated');
  return res.json();
}

/**
 * Upload a PDF file for analysis.
 */
export async function uploadPaper(file, provider = 'gemini') {
  const formData = new FormData();
  formData.append('file', file);
  formData.append('provider', provider);

  const res = await authFetch(`${API_BASE}/papers/upload`, {
    method: 'POST',
    body: formData,
  });

  if (!res.ok) {
    const err = await res.json().catch(() => ({ detail: 'Upload failed' }));
    throw new Error(err.detail || 'Upload failed');
  }
  return res.json();
}

/**
 * Upload a paper from URL (arXiv, DOI, etc.)
 */
export async function uploadPaperURL(url, provider = 'gemini') {
  const res = await authFetch(`${API_BASE}/papers/upload-url`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ url, provider }),
  });

  if (!res.ok) {
    const err = await res.json().catch(() => ({ detail: 'Upload failed' }));
    throw new Error(err.detail || 'Upload failed');
  }
  return res.json();
}

/**
 * Get full paper data with all analysis results.
 */
export async function getPaper(paperId) {
  const res = await authFetch(`${API_BASE}/papers/${paperId}`);
  if (!res.ok) throw new Error('Paper not found');
  return res.json();
}

/**
 * List all papers in the library.
 */
export async function listPapers() {
  const res = await authFetch(`${API_BASE}/papers/`);
  if (!res.ok) throw new Error('Failed to fetch papers');
  return res.json();
}

/**
 * Trigger a specific agent analysis.
 */
export async function triggerAnalysis(paperId, agent, provider = 'gemini', params = {}) {
  const res = await authFetch(`${API_BASE}/papers/${paperId}/analyze`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ agent, provider, params }),
  });
  if (!res.ok) throw new Error('Analysis trigger failed');
  return res.json();
}

/**
 * Get analysis status for a paper.
 */
export async function getAnalysisStatus(paperId) {
  const res = await authFetch(`${API_BASE}/papers/${paperId}/status`);
  if (!res.ok) throw new Error('Status check failed');
  return res.json();
}

/**
 * Send a chat message about a paper.
 */
export async function chatWithPaper(paperId, message, provider = 'gemini', history = []) {
  const res = await authFetch(`${API_BASE}/papers/${paperId}/chat`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ message, provider, history }),
  });
  if (!res.ok) throw new Error('Chat request failed');
  return res.json();
}

/**
 * Get citation graph data.
 */
export async function getCitationGraph(paperId) {
  const res = await authFetch(`${API_BASE}/papers/${paperId}/citations/graph`);
  if (!res.ok) throw new Error('Citation graph not available');
  return res.json();
}

/**
 * Get full citation data.
 */
export async function getCitations(paperId) {
  const res = await authFetch(`${API_BASE}/papers/${paperId}/citations`);
  if (!res.ok) throw new Error('Citations not available');
  return res.json();
}

/**
 * Run gap analysis across multiple papers.
 */
export async function runGapAnalysis(paperIds, provider = 'gemini') {
  const res = await authFetch(`${API_BASE}/papers/gap-analysis`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ paper_ids: paperIds, provider }),
  });
  if (!res.ok) throw new Error('Gap analysis failed');
  return res.json();
}

/**
 * Get a specific figure from a paper.
 */
export async function getFigure(paperId, figureId) {
  const res = await authFetch(`${API_BASE}/papers/${paperId}/figures/${figureId}`);
  if (!res.ok) throw new Error('Figure not found');
  return res.json();
}

/**
 * Delete a paper.
 */
export async function deletePaper(paperId) {
  const res = await authFetch(`${API_BASE}/papers/${paperId}`, { method: 'DELETE' });
  if (!res.ok) throw new Error('Delete failed');
  return res.json();
}

/**
 * Check backend health.
 */
export async function healthCheck() {
  const res = await authFetch(`${API_BASE}/health`);
  if (!res.ok) throw new Error('Backend unreachable');
  return res.json();
}

/**
 * Fetch knowledge graph stats and memory analytics.
 */
export async function getMemoryStats() {
  const res = await authFetch(`${API_BASE}/memory/stats`);
  if (!res.ok) throw new Error('Failed to fetch memory stats');
  return res.json();
}

/**
 * Fetch the user's compiled learning profile.
 */
export async function getLearningProfile() {
  const res = await authFetch(`${API_BASE}/memory/profile`);
  if (!res.ok) throw new Error('Failed to fetch learning profile');
  return res.json();
}

/**
 * Mark a technical concept as understood.
 */
export async function understandConcept(conceptName) {
  const res = await authFetch(`${API_BASE}/memory/concepts/${encodeURIComponent(conceptName)}/understand`, {
    method: 'POST',
  });
  if (!res.ok) throw new Error('Failed to update concept mastery');
  return res.json();
}

/**
 * Trigger the memory reflection and consolidation cycle.
 */
export async function triggerReflection() {
  const res = await authFetch(`${API_BASE}/memory/reflect`, {
    method: 'POST',
  });
  if (!res.ok) throw new Error('Failed to trigger reflection cycle');
  return res.json();
}

/**
 * Fetch full knowledge graph nodes and edges.
 */
export async function getKnowledgeGraph() {
  const res = await authFetch(`${API_BASE}/knowledge/graph`);
  if (!res.ok) throw new Error('Failed to fetch knowledge graph data');
  return res.json();
}

/**
 * Fetch details for a specific knowledge graph node.
 */
export async function getNodeDetails(nodeId) {
  const res = await authFetch(`${API_BASE}/knowledge/node/${encodeURIComponent(nodeId)}`);
  if (!res.ok) throw new Error('Failed to fetch node details');
  return res.json();
}

/**
 * Trigger manual reflection and expansion of the knowledge graph.
 */
export async function expandGraph() {
  const res = await authFetch(`${API_BASE}/knowledge/expand`, {
    method: 'POST',
  });
  if (!res.ok) throw new Error('Failed to trigger graph reflection');
  return res.json();
}

/**
 * Fetch all research projects.
 */
export async function getProjects() {
  const res = await authFetch(`${API_BASE}/projects`);
  if (!res.ok) throw new Error('Failed to fetch research projects');
  return res.json();
}

/**
 * Create a new research project.
 */
export async function createProject(projectData) {
  const res = await authFetch(`${API_BASE}/projects`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(projectData),
  });
  if (!res.ok) throw new Error('Failed to create research project');
  return res.json();
}

/**
 * Delete a research project.
 */
export async function deleteProject(projectId) {
  const res = await authFetch(`${API_BASE}/projects/${projectId}`, {
    method: 'DELETE',
  });
  if (!res.ok) throw new Error('Failed to delete research project');
  return res.json();
}

/**
 * Chat with the personal Research Mentor.
 */
export async function chatWithMentor(message, history = [], provider = 'gemini') {
  const res = await authFetch(`${API_BASE}/mentor/chat`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ message, history, provider }),
  });
  if (!res.ok) throw new Error('Mentor chat request failed');
  return res.json();
}

/**
 * Fetch custom-tailored step-by-step concept learning roadmap.
 */
export async function getMentorRoadmap() {
  const res = await authFetch(`${API_BASE}/mentor/roadmap`);
  if (!res.ok) throw new Error('Failed to fetch learning roadmap');
  return res.json();
}

/**
 * Fetch weak topics list from the mentor.
 */
export async function getWeakTopics() {
  const res = await authFetch(`${API_BASE}/mentor/weak-topics`);
  if (!res.ok) throw new Error('Failed to fetch weak topics');
  return res.json();
}

/**
 * Fetch mastered topics list from the mentor.
 */
export async function getMasteredTopics() {
  const res = await authFetch(`${API_BASE}/mentor/mastered`);
  if (!res.ok) throw new Error('Failed to fetch mastered topics');
  return res.json();
}

/**
 * Fetch customized revision suggestions.
 */
export async function getRevisionSuggestions() {
  const res = await authFetch(`${API_BASE}/mentor/revision`);
  if (!res.ok) throw new Error('Failed to fetch revision suggestions');
  return res.json();
}

/**
 * Fetch reading paper recommendations.
 */
export async function getPaperRecommendations() {
  const res = await authFetch(`${API_BASE}/recommendations/papers`);
  if (!res.ok) throw new Error('Failed to fetch paper recommendations');
  return res.json();
}

/**
 * Fetch author recommendations.
 */
export async function getAuthorRecommendations() {
  const res = await authFetch(`${API_BASE}/recommendations/authors`);
  if (!res.ok) throw new Error('Failed to fetch author recommendations');
  return res.json();
}

/**
 * Fetch dataset recommendations.
 */
export async function getDatasetRecommendations() {
  const res = await authFetch(`${API_BASE}/recommendations/datasets`);
  if (!res.ok) throw new Error('Failed to fetch dataset recommendations');
  return res.json();
}

/**
 * Fetch textbook recommendations.
 */
export async function getBookRecommendations() {
  const res = await authFetch(`${API_BASE}/recommendations/books`);
  if (!res.ok) throw new Error('Failed to fetch book recommendations');
  return res.json();
}

/**
 * Fetch course recommendations.
 */
export async function getCourseRecommendations() {
  const res = await authFetch(`${API_BASE}/recommendations/courses`);
  if (!res.ok) throw new Error('Failed to fetch course recommendations');
  return res.json();
}

/**
 * Fetch unified chronological timeline events.
 */
export async function getTimeline() {
  const res = await authFetch(`${API_BASE}/timeline`);
  if (!res.ok) throw new Error('Failed to fetch timeline events');
  return res.json();
}

/**
 * Fetch summarized user metrics for the dashboard.
 */
export async function getDashboardAnalytics() {
  const res = await authFetch(`${API_BASE}/analytics/dashboard`);
  if (!res.ok) throw new Error('Failed to fetch dashboard metrics');
  return res.json();
}

/**
 * Fetch consecutive active days count.
 */
export async function getStreak() {
  const res = await authFetch(`${API_BASE}/analytics/streak`);
  if (!res.ok) throw new Error('Failed to fetch streak data');
  return res.json();
}

/**
 * Fetch user configuration settings.
 */
export async function getSettings() {
  const res = await authFetch(`${API_BASE}/settings`);
  if (!res.ok) throw new Error('Failed to fetch user settings');
  return res.json();
}

/**
 * Update user settings preferences.
 */
export async function updateSettings(settingsData) {
  const res = await authFetch(`${API_BASE}/settings`, {
    method: 'PUT',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(settingsData),
  });
  if (!res.ok) throw new Error('Failed to update user settings');
  return res.json();
}

/**
 * Check background task status.
 */
export async function getJobStatus(jobId) {
  const res = await authFetch(`${API_BASE}/jobs/${encodeURIComponent(jobId)}`);
  if (!res.ok) throw new Error('Failed to fetch job status');
  return res.json();
}

/**
 * Create a text highlight.
 */
export async function addHighlight(paperId, highlightData) {
  const res = await authFetch(`${API_BASE}/papers/${paperId}/highlight`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(highlightData),
  });
  if (!res.ok) throw new Error('Failed to save highlight');
  return res.json();
}

/**
 * Save a reader bookmark.
 */
export async function addBookmark(paperId, bookmarkData) {
  const res = await authFetch(`${API_BASE}/papers/${paperId}/bookmark`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(bookmarkData),
  });
  if (!res.ok) throw new Error('Failed to save bookmark');
  return res.json();
}

/**
 * Create a research note associated with a paper.
 */
export async function addNote(paperId, noteData) {
  const res = await authFetch(`${API_BASE}/papers/${paperId}/note`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(noteData),
  });
  if (!res.ok) throw new Error('Failed to save note');
  return res.json();
}
