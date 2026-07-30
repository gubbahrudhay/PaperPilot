'use client';

import Link from 'next/link';
import { usePathname } from 'next/navigation';
import { useState, useEffect } from 'react';

export default function Sidebar() {
  const pathname = usePathname();
  const [searchQuery, setSearchQuery] = useState('');

  const menuItems = [
    { label: 'Dashboard', path: '/' },
    { label: 'Library', path: '/library' },
    { label: 'Projects', path: '/projects' },
    { label: 'Knowledge Graph', path: '/graph' },
    { label: 'Chat', path: '/chat' },
    { label: 'Research Mentor', path: '/mentor' },
    { label: 'Settings', path: '/settings' },
  ];

  return (
    <aside className="sidebar">
      {/* Brand Logo */}
      <Link href="/" className="sidebar-logo">
        <span className="sidebar-logo-text">ResearchLens</span>
      </Link>

      {/* Global Search */}
      <div className="sidebar-search">
        <input
          type="text"
          className="sidebar-search-input"
          placeholder="Search memories, papers..."
          value={searchQuery}
          onChange={(e) => setSearchQuery(e.target.value)}
        />
        <kbd className="sidebar-search-kbd">⌘K</kbd>
      </div>

      {/* Navigation Menu */}
      <nav className="sidebar-menu-wrapper">
        <ul className="sidebar-menu">
          {menuItems.map((item) => {
            const isActive = pathname === item.path;
            return (
              <li key={item.path}>
                <Link
                  href={item.path}
                  className={`sidebar-link ${isActive ? 'active' : ''}`}
                >
                  <span>{item.label}</span>
                </Link>
              </li>
            );
          })}
        </ul>
      </nav>
      
      {/* Spacer to push anything else down if needed */}
      <div style={{ flex: 1 }}></div>
    </aside>
  );
}
