'use client';

import { useEffect, useState } from 'react';
import { useRouter, usePathname } from 'next/navigation';
import Sidebar from './Sidebar';

export default function AppWrapper({ children }) {
  const router = useRouter();
  const pathname = usePathname();
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    async function checkSetup() {
      try {
        const API_BASE = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8080/api/v1';
        const res = await fetch(`${API_BASE}/setup/status`);
        if (res.ok) {
          const data = await res.json();
          if (!data.completed && pathname !== '/setup') {
            router.push('/setup');
          } else if (data.completed && pathname === '/setup') {
            router.push('/');
          }
        }
      } catch (err) {
        console.error('Failed to check setup status:', err);
      } finally {
        setLoading(false);
      }
    }
    checkSetup();
  }, [pathname, router]);

  if (loading) {
    return (
      <div style={{
        display: 'flex',
        height: '100vh',
        width: '100vw',
        alignItems: 'center',
        justifyContent: 'center',
        background: 'var(--bg-primary)',
        color: 'var(--text-primary)',
        fontSize: '1rem',
        gap: '1rem',
        flexDirection: 'column'
      }}>
        <div className="spinner" style={{ width: '40px', height: '40px', borderWidth: '3px' }} />
        <span style={{ fontSize: '0.85rem', color: 'var(--text-secondary)', fontWeight: 500 }}>
          Initializing Research Lens...
        </span>
      </div>
    );
  }

  // Render Setup page standalone (no sidebar)
  if (pathname === '/setup') {
    return <div style={{ minHeight: '100vh', width: '100vw', background: 'var(--bg-primary)', position: 'relative', zIndex: 1 }}>{children}</div>;
  }

  return (
    <div className="app-container">
      <Sidebar />
      <div className="main-content-wrapper" style={{ flex: 1, minWidth: 0 }}>
        <main className="main-content">
          {children}
        </main>
      </div>
    </div>
  );
}
