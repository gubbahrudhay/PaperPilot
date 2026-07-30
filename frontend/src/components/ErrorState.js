'use client';

/**
 * Reusable error/empty state components for the Research Lens application.
 * Each component provides a user-friendly explanation and remediation steps.
 */

export function NoPapers() {
  return (
    <EmptyState
      title="No papers yet"
      description="Upload your first PDF to begin building your research brain."
      action={{ label: 'Go to Dashboard', href: '/' }}
    />
  );
}

export function OllamaOffline({ url = 'http://localhost:11434' }) {
  return (
    <EmptyState
      title="Ollama isn't running"
      description="Start Ollama and refresh this page."
      detail={`Current URL: ${url}`}
      action={{ label: 'Refresh', onClick: () => window.location.reload() }}
    />
  );
}

export function NoModels() {
  return (
    <EmptyState
      title="No Ollama models found"
      description="You need at least one model to use AI features."
      detail="Run: ollama pull llama3.2"
      action={{ label: 'Refresh', onClick: () => window.location.reload() }}
    />
  );
}

export function BackendUnavailable() {
  return (
    <EmptyState
      title="Backend unavailable"
      description="The Research Lens API server is not responding."
      detail="Make sure Docker Compose is running: docker compose up -d"
      action={{ label: 'Retry', onClick: () => window.location.reload() }}
      severity="error"
    />
  );
}

export function DatabaseOffline() {
  return (
    <EmptyState
      title="Database offline"
      description="PostgreSQL is not responding. Your data is safe but temporarily inaccessible."
      detail="Check Docker logs: docker compose logs postgres"
      action={{ label: 'Retry', onClick: () => window.location.reload() }}
      severity="error"
    />
  );
}

export function NoKnowledge() {
  return (
    <EmptyState
      title="No knowledge yet"
      description="Your knowledge graph is empty. Upload and analyze papers to start building connections."
      action={{ label: 'Go to Dashboard', href: '/' }}
    />
  );
}

/**
 * Generic reusable empty/error state component.
 */
export default function EmptyState({ 
  title, 
  description, 
  detail, 
  action, 
  severity = 'info' 
}) {
  const borderColor = severity === 'error' ? 'var(--accent-rose)' : 'var(--border-subtle)';
  const bgColor = severity === 'error' ? 'rgba(221, 44, 0, 0.03)' : 'var(--bg-secondary)';

  return (
    <div style={{
      padding: '2rem',
      borderRadius: '12px',
      border: `1px solid ${borderColor}`,
      background: bgColor,
      textAlign: 'center',
      maxWidth: '480px',
      margin: '2rem auto'
    }}>
      <h3 style={{ 
        fontSize: '1.1rem', 
        fontWeight: 600, 
        color: 'var(--text-primary)', 
        marginBottom: '0.5rem' 
      }}>
        {title}
      </h3>
      <p style={{ 
        fontSize: '0.85rem', 
        color: 'var(--text-secondary)', 
        lineHeight: 1.5,
        marginBottom: detail ? '0.75rem' : '1rem'
      }}>
        {description}
      </p>
      {detail && (
        <code style={{
          display: 'block',
          fontSize: '0.8rem',
          color: 'var(--text-tertiary)',
          background: 'var(--bg-primary)',
          padding: '0.5rem 0.75rem',
          borderRadius: '6px',
          marginBottom: '1rem',
          wordBreak: 'break-all'
        }}>
          {detail}
        </code>
      )}
      {action && (
        action.href ? (
          <a
            href={action.href}
            style={{
              display: 'inline-block',
              padding: '0.5rem 1.25rem',
              fontSize: '0.85rem',
              fontWeight: 600,
              borderRadius: '8px',
              background: 'var(--text-primary)',
              color: 'var(--bg-primary)',
              textDecoration: 'none',
              transition: 'opacity 0.15s ease'
            }}
          >
            {action.label}
          </a>
        ) : (
          <button
            onClick={action.onClick}
            style={{
              padding: '0.5rem 1.25rem',
              fontSize: '0.85rem',
              fontWeight: 600,
              borderRadius: '8px',
              background: 'var(--text-primary)',
              color: 'var(--bg-primary)',
              border: 'none',
              cursor: 'pointer',
              transition: 'opacity 0.15s ease'
            }}
          >
            {action.label}
          </button>
        )
      )}
    </div>
  );
}
